from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from openinference.instrumentation.crewai import CrewAIInstrumentor
from openinference.instrumentation.openai import OpenAIInstrumentor

from config.phoenix_config import (
    PHOENIX_COLLECTOR_ENDPOINT,
    PHOENIX_PROJECT_NAME,
)
from observability.pii_redacting_span_processor import PIIRedactingSpanProcessor


def setup_tracing() -> None:
    """Initializes OpenTelemetry tracing with PII redaction, pointed at Phoenix."""
    resource = Resource.create(
        attributes={
            "openinference.project.name": PHOENIX_PROJECT_NAME,
            "project_name": PHOENIX_PROJECT_NAME,
            "service.name": PHOENIX_PROJECT_NAME,
        }
    )

    tracer_provider = TracerProvider(resource=resource)

    exporter = OTLPSpanExporter(
        endpoint=PHOENIX_COLLECTOR_ENDPOINT,
        headers={"x-phoenix-project-name": PHOENIX_PROJECT_NAME},
    )

    # Every span is redacted before it is exported to Phoenix
    tracer_provider.add_span_processor(PIIRedactingSpanProcessor(exporter=exporter))
    trace.set_tracer_provider(tracer_provider)

    CrewAIInstrumentor().instrument(tracer_provider=tracer_provider)
    OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)
