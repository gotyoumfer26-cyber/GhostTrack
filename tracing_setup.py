"""
OpenTelemetry tracing setup for GhostTrack OSINT tool.

Exports traces to console (development) or external backends (production).
"""

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, BatchSpanProcessor
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
import os
import sys


def init_tracing(service_name: str):
    """
    Initialize OpenTelemetry tracing for the application.
    
    Configurable via environment variables:
    - JAEGER_AGENT_HOST: Jaeger agent host (default: localhost)
    - JAEGER_AGENT_PORT: Jaeger agent port (default: 6831)
    - OTEL_EXPORTER_OTLP_ENDPOINT: OTLP gRPC endpoint
    - OTEL_EXPORTER_CONSOLE: Set to 'true' for console output
    
    Args:
        service_name: Name of the service for trace attribution
    """
    resource = Resource.create({SERVICE_NAME: service_name})
    tracer_provider = TracerProvider(resource=resource)
    
    # Configure exporters based on environment
    jaeger_host = os.getenv("JAEGER_AGENT_HOST")
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    console_export = os.getenv("OTEL_EXPORTER_CONSOLE", "true").lower() == "true"
    
    if jaeger_host:
        # Jaeger exporter for distributed tracing
        jaeger_port = int(os.getenv("JAEGER_AGENT_PORT", 6831))
        jaeger_exporter = JaegerExporter(
            agent_host_name=jaeger_host,
            agent_port=jaeger_port,
        )
        tracer_provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
        print(f"[Tracing] Jaeger exporter configured: {jaeger_host}:{jaeger_port}", file=sys.stderr)
    
    elif otlp_endpoint:
        # OTLP gRPC exporter
        otlp_exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
        tracer_provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
        print(f"[Tracing] OTLP exporter configured: {otlp_endpoint}", file=sys.stderr)
    
    if console_export or (not jaeger_host and not otlp_endpoint):
        # Console exporter for development/debugging
        from opentelemetry.exporter.jaeger.thrift import ConsoleSpanExporter
        try:
            console_exporter = ConsoleSpanExporter()
            tracer_provider.add_span_processor(SimpleSpanProcessor(console_exporter))
        except Exception:
            # Fallback: use in-memory exporter
            pass
        if not jaeger_host and not otlp_endpoint:
            print("[Tracing] Console exporter enabled (development mode)", file=sys.stderr)
    
    trace.set_tracer_provider(tracer_provider)


def get_tracer(module_name: str) -> trace.Tracer:
    """Get a tracer instance for the given module."""
    return trace.get_tracer(module_name)
