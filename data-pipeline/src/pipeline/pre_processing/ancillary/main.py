import pandas as pd

from pipeline.input_schemas import (
    get_aar_academies_schema,
    get_aar_central_services_schema,
    get_cdc_schema,
    get_cfo_schema,
    get_dsg_schema,
    get_gias_links_schema,
    get_gias_schema,
    get_head_teacher_breakdowns_schema,
    get_high_exec_pay_schema,
    get_high_needs_places_schema,
    get_hospital_schools_schema,
    get_ilr_schema,
    get_ks2_schema,
    get_ks4_schema,
    get_la_sen2_schema,
    get_la_statistical_neighbours_schema,
    get_lookup_la_schema,
    get_ons_population_schema,
    get_pru_schema,
    get_pupil_census_schema,
    get_sen_schema,
    get_workforce_census_schema,
)
from pipeline.pre_processing.aar.academies import prepare_aar_data
from pipeline.pre_processing.aar.central_services import prepare_central_services_data
from pipeline.utils.log import setup_logger
from pipeline.utils.storage import get_blob, raw_container, try_get_blob, write_blob

from .cdc import prepare_cdc_data
from .census import prepare_census_data
from .cfo import build_cfo_data
from .combined_gias import prepare_combined_gias_data
from .dsg import prepare_dsg_data
from .gias import predecessor_links
from .high_exec_pay import build_high_exec_pay_data
from .high_needs_places import prepare_high_needs_places_data
from .hospital_schools import prepare_hospital_schools_data
from .ilr import build_ilr_data
from .ks2 import prepare_ks2_data
from .ks4 import prepare_ks4_data, prepare_la_ks4_data
from .la_statistical_neighbours import prepare_la_statistical_neighbours
from .lookup_la import prepare_lookup_la_data
from .ons_population_estimates import prepare_ons_population_estimates
from .pru import prepare_pru_data
from .sen import prepare_sen_data
from .sen2 import prepare_sen2_data

logger = setup_logger("preprocessing-ancillary")


def pre_process_cdc(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    schema = get_cdc_schema(year)
    logger.info(f"Processing CDC Data: {run_type}/{year}/{schema.filename}")

    cdc_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{schema.filename}",
        encoding=schema.reader.encoding,
    )

    cdc = prepare_cdc_data(cdc_data, year)
    logger.info(f"CDC Data preprocessed {year=} shape: {cdc.shape}")

    write_blob("pre-processed", f"{run_type}/{run_id}/cdc.parquet", cdc.to_parquet())

    return cdc


def pre_process_census(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    workforce_schema = get_workforce_census_schema(year)
    pupil_schema = get_pupil_census_schema(year)
    try:
        htb_filename = get_head_teacher_breakdowns_schema(year).filename
    except ValueError:
        logger.info(f"No head teacher breakdowns schema configured for {year}")
        htb_filename = None

    logger.info(
        f"Processing Census Data: {run_type}/{year}/{workforce_schema.filename}"
    )

    workforce_census_data = get_blob(
        raw_container, f"{run_type}/{year}/{workforce_schema.filename}"
    )
    head_teacher_breakdowns_census_data = (
        try_get_blob(raw_container, f"{run_type}/{year}/{htb_filename}")
        if htb_filename is not None
        else None
    )
    pupil_census_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{pupil_schema.filename}",
        encoding=pupil_schema.reader.encoding,
    )

    census = prepare_census_data(
        workforce_census_data,
        head_teacher_breakdowns_census_data,
        pupil_census_data,
        year,
    )
    logger.info(f"Census Data preprocessed {year=} shape: {census.shape}")

    write_blob(
        "pre-processed",
        f"{run_type}/{run_id}/census.parquet",
        census.to_parquet(),
    )

    return census


def pre_process_sen(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    schema = get_sen_schema(year)
    logger.info(f"Processing SEN Data: {run_type}/{year}/{schema.filename}")

    sen_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{schema.filename}",
        encoding=schema.reader.encoding,
    )

    sen = prepare_sen_data(sen_data, year)
    logger.info(f"SEN Data preprocessed {year=} shape: {sen.shape}")

    write_blob("pre-processed", f"{run_type}/{run_id}/sen.parquet", sen.to_parquet())

    return sen


def pre_process_ks2(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    schema = get_ks2_schema(year)
    logger.info(f"Processing KS2 Data: {run_type}/{year}/{schema.filename}")

    ks2_data = try_get_blob(raw_container, f"{run_type}/{year}/{schema.filename}")

    ks2 = prepare_ks2_data(ks2_data, year)
    logger.info(f"KS2 Data preprocessed {year=} shape: {ks2.shape}")

    write_blob("pre-processed", f"{run_type}/{run_id}/ks2.parquet", ks2.to_parquet())

    return ks2


def pre_process_ks4(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    schema = get_ks4_schema(year)
    logger.info(f"Processing KS4 Data: {run_type}/{year}/{schema.filename}")

    ks4_data = try_get_blob(raw_container, f"{run_type}/{year}/{schema.filename}")

    ks4 = prepare_ks4_data(ks4_data, year)
    logger.info(f"KS4 Data preprocessed {year=} shape: {ks4.shape}")

    write_blob("pre-processed", f"{run_type}/{run_id}/ks4.parquet", ks4.to_parquet())

    return ks4


def pre_process_la_ks4(s251_year: int) -> tuple[pd.DataFrame, float] | None:
    schema = get_ks4_schema(s251_year)
    logger.info(f"Processing LA KS4 Data: default/{s251_year}/{schema.filename}")

    if ks4_data := try_get_blob(
        raw_container, f"default/{s251_year}/{schema.filename}"
    ):
        la_ks4 = prepare_la_ks4_data(ks4_data, year=s251_year)
        logger.info(f"Preprocessed LA KS4 data for {s251_year}")
        return la_ks4

    logger.info(f"LA KS4 data for {s251_year} not found")
    return None


def pre_process_academy_ar(
    run_type: str, year: int, run_id: str
) -> pd.DataFrame | None:
    """
    Process AAR data.

    Note: depending on the timing, the AAR data may not be present for
    the `year`.

    :param run_type: "default" or "custom"
    :param year: financial year in question
    :param run_id: unique identifer for data-writes
    :return: processed AAR data, if present
    """
    schema = get_aar_academies_schema(year)
    if academy_ar_data := try_get_blob(
        raw_container,
        f"{run_type}/{year}/{schema.filename}",
        encoding=schema.reader.encoding,
    ):
        logger.info(f"Processing Academy AR Data: {run_type}/{year}/{schema.filename}")

        aar = prepare_aar_data(academy_ar_data, year)
        logger.info(f"AAR Data preprocessed {year=} shape: {aar.shape}")

        write_blob(
            "pre-processed",
            f"{run_type}/{run_id}/aar.parquet",
            aar.to_parquet(),
        )

        return aar

    return None


def pre_process_combined_gias(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    """Combined gias is called schools in the database"""
    gias_schema = get_gias_schema(year)
    gias_links_schema = get_gias_links_schema(year)

    logger.info(f"Processing GIAS Data: {run_type}/{year}/{gias_schema.filename}")
    gias_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{gias_schema.filename}",
        encoding=gias_schema.reader.encoding,
    )
    logger.info(
        f"Processing GIAS-links Data: {run_type}/{year}/{gias_links_schema.filename}"
    )
    gias_links_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{gias_links_schema.filename}",
        encoding=gias_links_schema.reader.encoding,
    )

    schools = prepare_combined_gias_data(gias_data, gias_links_data, year)
    logger.info(f"Schools Data preprocessed {year=} shape: {schools.shape}")

    write_blob(
        "pre-processed",
        f"{run_type}/{run_id}/schools.parquet",
        schools.to_parquet(),
    )

    return schools


def pre_process_gias_links(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    """
    Generate the GIAS-links dataset.

    Note: this is distinct from the "gias" data insofar as this only
    contains GIAS-links and retains _all_ rows.

    :param run_type: "default" or "custom"
    :param year: financial year in question
    :param run_id: unique identifer for data-writes
    :return: GIAS-links data
    """
    schema = get_gias_links_schema(year)
    logger.info(f"Processing GIAS-links data: {run_type}/{year}/{schema.filename}")
    gias_links_data = get_blob(
        raw_container,
        f"{run_type}/{year}/{schema.filename}",
        encoding=schema.reader.encoding,
    )

    gias_links = predecessor_links(gias_links_data, year)

    write_blob(
        "pre-processed",
        f"{run_type}/{run_id}/gias_links.parquet",
        gias_links.to_parquet(),
    )

    return gias_links


def pre_process_ilr_data(
    run_type: str,
    year: int,
    run_id: str,
    gias: pd.DataFrame,
) -> pd.DataFrame | None:
    """
    Process ILR data.

    :param run_type: should only be "default"
    :param run_id: unique identifer for data-writes
    :param year: financial year in question
    :param schools: data containing URN/UKPRN mappings
    :return: ILR data, if present for the year in question
    """
    filename = get_ilr_schema(year).filename
    if ilr_data := try_get_blob(
        raw_container,
        f"{run_type}/{year}/{filename}",
    ):
        return build_ilr_data(
            ilr_data,
            gias,
            year,
        )

    return None


def pre_process_high_exec_pay(
    run_type: str,
    year: int,
    run_id: str,
) -> pd.DataFrame | None:
    """
    Process high exec pay data.

    :param run_type: should only be "default"
    :param run_id: unique identifer for data-writes
    :param year: financial year in question
    :return: High exec pay data, if present for the year in question
    """
    filename = get_high_exec_pay_schema(year).filename
    if high_exec_pay_data := try_get_blob(
        raw_container,
        f"{run_type}/{year}/{filename}",
    ):
        return build_high_exec_pay_data(
            high_exec_pay_data,
            year,
        )

    return None


def pre_process_cfo(run_type: str, year: int, run_id: str) -> pd.DataFrame:
    filename = get_cfo_schema(year).filename
    logger.info(f"Processing CFO Data: {run_type}/{year}/{filename}")

    cfo_data = get_blob(raw_container, f"{run_type}/{year}/{filename}")

    cfo = build_cfo_data(cfo_data, year)

    write_blob(
        "pre-processed",
        f"{run_type}/{run_id}/cfo.parquet",
        cfo.to_parquet(),
    )

    return cfo


def pre_process_central_services(
    run_type: str, year: int, run_id: str
) -> pd.DataFrame | None:
    schema = get_aar_central_services_schema(year)
    logger.info(f"Building Central Services Data: {run_type}/{year}/{schema.filename}")

    if academies_data := try_get_blob(
        raw_container,
        f"{run_type}/{year}/{schema.filename}",
        encoding=schema.reader.encoding,
    ):
        central_services = prepare_central_services_data(academies_data, year)
        logger.info(
            f"Central Services Data preprocessed {year=} shape: {central_services.shape}"
        )

        write_blob(
            "pre-processed",
            f"{run_type}/{run_id}/central_services.parquet",
            central_services.to_parquet(),
        )

        return central_services

    return None


def pre_process_la_statistical_neighbours(s251_year, run_id):
    filename = get_la_statistical_neighbours_schema(s251_year).filename
    logger.info(f"Reading LA statistical neighbours: default/{s251_year}/{filename}")
    la_statistical_neighbours_data = get_blob(
        raw_container,
        f"default/{s251_year}/{filename}",
    )
    la_statistical_neighbours = prepare_la_statistical_neighbours(
        la_statistical_neighbours_data, s251_year
    )
    return la_statistical_neighbours


def pre_process_ons_population_estimates(s251_year, run_id):
    filename = get_ons_population_schema(s251_year).filename
    logger.info(f"Reading ONS LA population data: default/{s251_year}/{filename}")
    la_ons_data = get_blob(
        raw_container,
        f"default/{s251_year}/{filename}",
    )
    ons_population_estimates = prepare_ons_population_estimates(la_ons_data, s251_year)
    return ons_population_estimates


def pre_process_sen2(s251_year, run_id):
    filename = get_la_sen2_schema(s251_year).filename
    logger.info(f"Reading LA SEN2 ECHP plan data: default/{s251_year}/{filename}")
    la_sen2_data = get_blob(
        raw_container,
        f"default/{s251_year}/{filename}",
    )
    sen2 = prepare_sen2_data(la_sen2_data, s251_year)
    return sen2


def pre_process_dsg(s251_year):
    try:
        filename = get_dsg_schema(s251_year).filename
    except ValueError:
        logger.info(f"No DSG schema configured for {s251_year}")
        return None
    if dsg_data := try_get_blob(raw_container, f"default/{s251_year}/{filename}"):
        dsg = prepare_dsg_data(dsg_data, s251_year)
        logger.info(f"Preprocessed DSG data for {s251_year}")
        return dsg
    logger.info(f"DSG data for {s251_year} not found")
    return None


def pre_process_high_needs_places(s251_year):
    try:
        filename = get_high_needs_places_schema(s251_year).filename
    except ValueError:
        logger.info(f"No high needs places schema configured for {s251_year}")
        return None
    if place_numbers_data := try_get_blob(
        raw_container, f"default/{s251_year}/{filename}"
    ):
        high_needs_places = prepare_high_needs_places_data(
            place_numbers_data, s251_year
        )
        logger.info(f"Preprocessed high needs places data for {s251_year}")
        return high_needs_places
    logger.info(f"High needs places data for {s251_year} not found")
    return None


def pre_process_pru_data(run_type, cfr_year):
    filename = get_pru_schema(cfr_year).filename
    if pru_blob_this_year := try_get_blob(
        raw_container, f"default/{cfr_year}/{filename}"
    ):
        return prepare_pru_data(pru_blob_this_year, year=cfr_year)
    return None


def pre_process_hospital_schools_data(run_type, cfr_year):
    filename = get_hospital_schools_schema(cfr_year).filename
    if hospital_schools_blob_this_year := try_get_blob(
        raw_container, f"default/{cfr_year}/{filename}"
    ):
        return prepare_hospital_schools_data(
            hospital_schools_blob_this_year, year=cfr_year
        )
    return None


def pre_process_lookup_la_data(run_type, cfr_year):
    filename = get_lookup_la_schema(cfr_year).filename
    if lookup_la_blob := try_get_blob(raw_container, f"default/{cfr_year}/{filename}"):
        return prepare_lookup_la_data(lookup_la_blob, year=cfr_year)
    return None
