from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float64
from feast.value_type import ValueType

account = Entity(name='account',join_keys=['account_id'],value_type=ValueType.INT64)
source = FileSource(path='/opt/airflow/data/features.parquet',timestamp_field='event_timestamp')
signals = FeatureView(name='signals', entities=[account], ttl=timedelta(days=1),
                      schema=[Field(name=n,dtype=Float64) for n in ('normalized_amount','velocity','distance')],
                      source=source, online=True)
