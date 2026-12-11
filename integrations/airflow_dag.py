from datetime import datetime, timezone
from airflow.decorators import dag, task


@dag(schedule=None, start_date=datetime(2026,1,1,tzinfo=timezone.utc), catchup=False)
def fraud_snapshot():
    @task
    def snapshot():
        from features import build
        import pandas as pd
        from pathlib import Path
        root = Path('/opt/airflow/data')
        build(root/'features.csv')
        frame = pd.read_csv(root/'features.csv', parse_dates=['event_timestamp'])
        frame.to_parquet(root/'features.parquet',index=False)
        return len(frame)

    @task
    def check(count):
        if count != 800:
            raise ValueError('incomplete snapshot')
    check(snapshot())


snapshot_dag = fraud_snapshot()
