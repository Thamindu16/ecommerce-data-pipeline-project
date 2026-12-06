"""Airflow DAG for the Olist e-commerce ETL pipeline.

Tasks (run in order):
    clean_data -> truncate_tables -> load_data -> validate_row_counts

The DAG reuses the existing scripts in src/ (clean_data.py, load_data.py).
"""
import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

# The project folder is mounted into the container at /opt/airflow/project
PROJECT_DIR = "/opt/airflow/project"
sys.path.insert(0, os.path.join(PROJECT_DIR, "src"))

default_args = {
    "owner": "thamindu",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}


def _prepare():
    # The scripts use relative paths such as data/raw/, so run from the project root.
    os.chdir(PROJECT_DIR)


def run_cleaning():
    _prepare()
    from clean_data import run_data_cleaning_pipeline

    run_data_cleaning_pipeline()


def truncate_tables():
    """Empty the tables first so re-running the DAG does not create duplicate rows."""
    _prepare()
    from sqlalchemy import text

    from load_data import TABLE_FILE_MAP, engine

    table_names = ", ".join(name for name, _ in TABLE_FILE_MAP)
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {table_names} CASCADE"))
    print(f"Truncated tables: {table_names}")


def run_loading():
    _prepare()
    from load_data import load_data_to_postgres

    load_data_to_postgres()


def validate_row_counts():
    """Data-quality check: every table must have the same number of rows as its processed CSV."""
    _prepare()
    import pandas as pd
    from sqlalchemy import text

    from load_data import TABLE_FILE_MAP, engine

    problems = []
    with engine.connect() as conn:
        for table_name, file_path in TABLE_FILE_MAP:
            expected = len(pd.read_csv(file_path))
            actual = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
            status = "OK" if actual == expected else "MISMATCH"
            print(f"{table_name}: csv={expected}, table={actual} -> {status}")
            if actual != expected:
                problems.append(table_name)

    if problems:
        raise ValueError(f"Row count mismatch in: {', '.join(problems)}")
    print("All row counts match.")


with DAG(
    dag_id="olist_etl_pipeline",
    description="Clean Olist CSV files, load them into PostgreSQL and validate the row counts",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule=None,  # run manually from the Airflow UI
    catchup=False,
    tags=["olist", "etl"],
) as dag:
    clean = PythonOperator(task_id="clean_data", python_callable=run_cleaning)
    truncate = PythonOperator(task_id="truncate_tables", python_callable=truncate_tables)
    load = PythonOperator(task_id="load_data", python_callable=run_loading)
    validate = PythonOperator(task_id="validate_row_counts", python_callable=validate_row_counts)

    clean >> truncate >> load >> validate
