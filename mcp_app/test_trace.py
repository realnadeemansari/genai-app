
import time
from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from observability import tracer

with tracer.start_as_current_span("test_application") as span:
    span.set_attribute("test.name", "mcp-policy-agent")
    span.set_attribute("test.environment", "local")
    with tracer.start_as_current_span("test_mcp_operation"):
        time.sleep(1)
    span.set_status(Status(StatusCode.OK))
trace.get_tracer_provider().force_flush()
print("Test trace exported")
