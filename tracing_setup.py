"""
OpenTelemetry tracing setup for GhostTrack OSINT tool.

Initializes tracing with console exporter for local development.
Can be extended to use OTLP exporter for production observability.
"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
import os


def init_tracing(service_name: str):
    """
    Initialize OpenTelemetry tracing for the application.
    
    Exports spans to:
    - Jaeger (default at localhost:6831) if JAEGER_AGENT_HOST env var is set
    - OTLP gRPC exporter if OTEL_EXPORTER_OTLP_ENDPOINT is set
    - Console exporter otherwise (for development)
    
    Args:
        service_name: Name of the service for trace attribution
    """
    # Create resource
    resource = Resource.create({
        SERVICE_NAME: service_name
    })
    
    # Create tracer provider
    tracer_provider = TracerProvider(resource=resource)
    
    # Configure exporter based on environment
    jaeger_host = os.getenv("JAEGER_AGENT_HOST")
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    
    if jaeger_host:
        # Use Jaeger exporter if configured
        jaeger_exporter = JaegerExporter(
            agent_host_name=jaeger_host,
            agent_port=int(os.getenv("JAEGER_AGENT_PORT", 6831)),
        )
        tracer_provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
    elif otlp_endpoint:
        # Use OTLP gRPC exporter if configured
        otlp_exporter = OTLPSpanExporter(endpoint=otlp_endpoint)
        tracer_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    else:
        # Default: console exporter for development
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor
        from opentelemetry.exporter.trace.jaeger.thrift import JaegerExporter as ConsoleExporter
        try:
            from opentelemetry.exporter.trace.in_memory_trace_exporter import InMemoryTraceExporter
            console_exporter = InMemoryTraceExporter()
            tracer_provider.add_span_processor(SimpleSpanProcessor(console_exporter))
        except ImportError:
            # Fallback: just initialize without console output
            pass
    
    # Set global tracer provider
    trace.set_tracer_provider(tracer_provider)


def get_tracer(module_name: str) -> trace.Tracer:
    """
    Get a tracer instance for the given module.
    
    Args:
        module_name: Name of the module requesting a tracer (typically __name__)
    
    Returns:
        A Tracer instance
    """
    return trace.get_tracer(module_name)
