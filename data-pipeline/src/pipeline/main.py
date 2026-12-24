import json
import os
import time
from contextlib import suppress
from typing import Dict, Optional

from azure.core.exceptions import ResourceNotFoundError
from azure.storage.queue import QueueClient, QueueMessage
from dotenv import load_dotenv

load_dotenv()

from pipeline.comparator_sets import run_comparator_sets_pipeline
from pipeline.laa_risk_scores import run_laa_risk_scores_pipeline
from pipeline.pre_processing import pre_process_custom_data, pre_process_data
from pipeline.rag import run_rag_pipeline, run_user_defined_rag_pipeline
from pipeline.utils.log import log_context, setup_logger
from pipeline.utils.stats import stats_collector
from pipeline.utils.message import (
    DefaultMessage,
    MessageType,
    PipelineEarlyExit,
    check_run_until_gate,
    get_message_type,
)
from pipeline.utils.stats import stats_collector
from pipeline.utils.storage import (
    complete_queue_name,
    connect_to_queue,
    dead_letter_dequeue_max,
    dead_letter_queue_name,
    get_queue_service_client,
    worker_queue_name,
)

logger = setup_logger("pipeline.main" if __name__ == "__main__" else __name__)
message_visibility_timeout = 300


def handle_msg(
    msg: QueueMessage,
    worker_queue: QueueClient,
    complete_queue: QueueClient,
):
    """
    Process an incoming message.

    Note: user-defined comparator sets will assume pre-processing has
    taken place for the year in question, failing if that does not hold
    true.

    :param msg: incoming message, triggering this process
    :param worker_queue: incoming message queue (for deletion)
    :param complete_queue: outcoming message queue (for completion)
    :return: updated message payload
    """
    msg_payload = json.loads(msg.content)
    run_type = msg_payload.get("runType", "default")

    with log_context(
        run_id=msg_payload.get("runId"),
        run_type=run_type,
        message_id=getattr(msg, "id", None),
    ):
        try:
            match get_message_type(message=msg_payload):
                case MessageType.Default:
                    logger.info("Starting default pipeline run...")
                    stats_collector.start_pipeline_run()
                    default_msg = DefaultMessage(msg_payload)

                    msg_payload["pre_process_duration"] = pre_process_data(
                        run_id=default_msg.run_id,
                        aar_year=default_msg.aar_year,
                        cfr_year=default_msg.cfr_year,
                        bfr_year=default_msg.bfr_year,
                        s251_year=default_msg.s251_year,
                        run_until=default_msg.run_until,
                        generate_cfr_transparency_file=default_msg.generate_cfr_transparency_file,
                    )
                    check_run_until_gate("pre-processing", default_msg.run_until)
                    if default_msg.derive_laa_risk_scores:
                        run_laa_risk_scores_pipeline(
                            cfr_year=default_msg.cfr_year, run_id=default_msg.run_id
                        )

                    msg_payload["comparator_set_duration"] = (
                        run_comparator_sets_pipeline(
                            run_type=run_type,
                            run_id=default_msg.run_id,
                        )
                    )
                    check_run_until_gate("comparators", default_msg.run_until)

                    msg_payload["rag_duration"] = run_rag_pipeline(
                        run_type=run_type,
                        run_id=default_msg.run_id,
                    )
                    check_run_until_gate("rag", default_msg.run_until)

                    msg_payload["stats"] = stats_collector.get_stats()
                    logger.info("Default pipeline run completed!")

                case MessageType.DefaultUserDefined:
                    logger.info("Starting user defined RAG pipeline run...")
                    msg_payload["rag_duration"] = run_user_defined_rag_pipeline(
                        year=msg_payload["year"],
                        run_id=msg_payload["runId"],
                        target_urn=int(msg_payload["urn"]),
                        comparator_set=list(map(int, msg_payload["payload"]["set"])),
                    )
                    logger.info("User defined RAG pipeline run completed!")

                case MessageType.Custom:
                    logger.info("Starting custom pipeline run...")
                    stats_collector.start_pipeline_run()
                    msg_payload["pre_process_duration"] = pre_process_custom_data(
                        run_id=msg_payload["runId"],
                        year=msg_payload["year"],
                        target_urn=int(msg_payload["urn"]),
                        custom_data={
                            k: v
                            for k, v in msg_payload["payload"].items()
                            if k != "kind"
                        },
                    )
                    msg_payload["comparator_set_duration"] = (
                        run_comparator_sets_pipeline(
                            run_type=run_type,
                            run_id=msg_payload["runId"],
                            target_urn=int(msg_payload["urn"]),
                        )
                    )
                    msg_payload["rag_duration"] = run_rag_pipeline(
                        run_type=run_type,
                        run_id=msg_payload["runId"],
                        target_urn=int(msg_payload["urn"]),
                    )
                    msg_payload["stats"] = stats_collector.get_stats()
                    logger.info("Custom pipeline run completed!")

            msg_payload["success"] = True
        except PipelineEarlyExit as exit_info:
            logger.info(f"Pipeline stopped early: {exit_info}")
            msg_payload["success"] = True
        except Exception as error:
            logger.exception(
                f"An exception occurred: {type(error).__name__}", exc_info=error
            )
            msg_payload["success"] = False
            msg_payload["error"] = str(error)
        finally:
            with suppress(ResourceNotFoundError):
                worker_queue.delete_message(msg)

            complete_queue.send_message(json.dumps(msg_payload), time_to_live=300)

    return msg_payload


def _check_msg_dequeue(
    message: QueueMessage,
    dead_letter_queue: QueueClient,
    origin_queue: QueueClient,
    dequeue_limit: int,
) -> None:
    """
    Determine whether to redirect to the dead-letter queue.

    If the message's `dequeue_count` exceeds the `dequeue_limit`, it is:

    1. added to the dead-letter queue.
    2. removed from the originating queue.

    The entire message (not just the payload) is serialised when passed
    to the dead-letter queue, for additional context.

    :param message: incoming message to check
    :param dead_letter_queue: target for messages exceeding the limit
    :param worker_queue: source for incoming messages
    :param dequeue_limit: retry limit for re-queued messages
    :raises Exception: when the retry limit is exceeded
    """
    if message.dequeue_count <= dequeue_limit:
        return

    logger.error(
        f"Message {message.id} has exceeded the retry limit of {dequeue_limit}."
    )
    dead_letter_queue.send_message(json.dumps(message, default=str))

    with suppress(ResourceNotFoundError):
        origin_queue.delete_message(message)

    raise Exception(
        f"Message {message.id} has exceeded the retry limit of {dequeue_limit}."
    )


def process_single_message(
    worker_queue_client, complete_queue_client, dead_letter_queue_client
) -> Optional[Dict]:
    """
    Receives and processes one message from the queue.

    Returns:
        A dictionary with processing results if a message was handled,
        otherwise None.
    """
    message = worker_queue_client.receive_message(
        visibility_timeout=message_visibility_timeout
    )
    if not message:
        return None

    with log_context(message_id=getattr(message, "id", None)):
        logger.info(f"Received message: {message.id}")
        logger.debug(f"Message {message.id} content: {message.content}")

        try:
            _check_msg_dequeue(
                message=message,
                dead_letter_queue=dead_letter_queue_client,
                origin_queue=worker_queue_client,
                dequeue_limit=dead_letter_dequeue_max,
            )

            result = handle_msg(message, worker_queue_client, complete_queue_client)
            logger.info(
                f"Processed message {message.id} (success={result.get('success')})"
            )
            logger.debug(f"Message {message.id} result: {result}")
            return result

        except Exception as e:
            logger.exception(f"Failed to process message {message.id}", exc_info=e)
            return {"success": False, "error": str(e)}


def main():
    queue_service_client = get_queue_service_client()

    worker_queue = connect_to_queue(queue_service_client, worker_queue_name)
    complete_queue = connect_to_queue(queue_service_client, complete_queue_name)
    dead_letter_queue = connect_to_queue(queue_service_client, dead_letter_queue_name)

    run_continuously = True if os.getenv("ENV") == "dev" else False

    if run_continuously:
        logger.info("Starting continuous message processing...")
        while True:
            try:
                result = process_single_message(
                    worker_queue, complete_queue, dead_letter_queue
                )
                if not result:
                    time.sleep(1)
            except Exception as error:
                logger.exception(
                    f"An unhandled exception occurred in the processing loop: {error}",
                    exc_info=error,
                )
                time.sleep(1)  # Wait a bit before retrying
    else:
        logger.info("Attempting to process one message...")
        try:
            result = process_single_message(
                worker_queue, complete_queue, dead_letter_queue
            )
            if not result:
                logger.info("No messages received.")
                return 0  # Success (no message)

            # Return 0 for success, 1 for failure
            return 0 if result.get("success", False) else 1
        except Exception as error:
            logger.exception(
                f"An unhandled exception occurred while processing a single message.",
                exc_info=error,
            )
            return 1  # Failure


if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
