"""Generate deterministic, allowlisted synthetic event features."""
from datetime import datetime, timedelta, timezone
import csv
from pathlib import Path
from model import dataset, FEATURES


def build(path):
    start = datetime(2026,1,1,tzinfo=timezone.utc)
    with Path(path).open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['account_id','event_timestamp',*FEATURES,'label'])
        for index,(values,label) in enumerate(dataset()):
            writer.writerow([index % 50, (start+timedelta(minutes=index)).isoformat(), *values,label])


if __name__ == '__main__':
    build('features.csv')
