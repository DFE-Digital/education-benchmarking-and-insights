import pandas as pd

from pipeline import input_schemas


def prepare_hospital_schools_data(hospital_schools_blob, year: int = 2025):
    schema = input_schemas.get_hospital_schools_schema(year)
    hospital_schools = input_schemas.read_source(hospital_schools_blob, schema)
    if schema.column_mappings:
        hospital_schools.rename(schema.column_mappings, axis=1, inplace=True)
    return hospital_schools
