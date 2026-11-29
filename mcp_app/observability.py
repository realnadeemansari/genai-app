import logging
from opentelemetry import trace, metrics
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter
)
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    PeriodicExportingMetricReader,
    ConsoleMetricExporter
)
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

resource = Resource.create({
    "service.name": "mcp-policy-agent",
    "service.version": "1.0.0",
    "deployment.environment": "development"
})

# Tracing
trace_provider = TracerProvider(resource=resource)
trace_provider.add_span_processor(
    BatchSpanProcessor(
        # ConsoleSpanExporter()
        OTLPSpanExporter(
            endpoint="localhost:4317",
            insecure=True,
        )
    )
)
trace.set_tracer_provider(trace_provider)
tracer = trace.get_tracer("mcp-policy-agent")
metric_reader = PeriodicExportingMetricReader(
    ConsoleMetricExporter(),
    export_interval_millis=5000
)
meter_provider = MeterProvider(
    resource=resource,
    metric_readers=[metric_reader]
)
metrics.set_meter_provider(meter_provider)
meter = metrics.get_meter("mcp-policy-agent")

request_counter = meter.create_counter(
    "agent.requests",
    description="Total agent requests"
)
tool_counter = meter.create_counter(
    "mcp.tool.calls",
    description="Total MCP tool calls"
)

tool_duration = meter.create_histogram(
    "mcp.tool.duration",
    unit="s",
    description="MCP tool execution duration"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger("mcp-policy-agent")
