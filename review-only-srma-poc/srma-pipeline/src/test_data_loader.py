from data_loader import (
    load_recommendations,
    load_metric_document,
)

# Mandatory dry-run protection
SAMPLE_SIZE = 3


recommendations = load_recommendations(
    "data/recommendations/sample_recommendations.csv"
)

metric_doc = load_metric_document(
    "data/metrics/sample_metric_doc.txt"
)

print("Recommendations loaded:")
print(recommendations.head(SAMPLE_SIZE))

print()
print("Rows loaded:", len(recommendations))

print()
print("Metric document preview:")
print(metric_doc[:200])