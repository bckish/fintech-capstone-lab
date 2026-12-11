"""Local OpenTelemetry console export and whylogs aggregate profile."""
import pandas as pd
import whylogs
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
with provider.get_tracer('fraud').start_as_current_span('profile') as span:
    frame = pd.read_csv('features.csv').drop(columns=['account_id','event_timestamp'])
    span.set_attribute('batch.rows', len(frame))
    profile = whylogs.log(frame).profile().view()
    profile.to_pandas().to_csv('summary.csv')
