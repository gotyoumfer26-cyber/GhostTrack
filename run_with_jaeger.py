#!/usr/bin/env python3
"""
Quick start script to run GhostTrack with Jaeger tracing.

Prerequisites:
1. Install dependencies: pip install -r requirements.txt
2. Download and run Jaeger All-in-One:
   - Download from: https://www.jaegertracing.io/download/#binaries
   - Or use Docker: docker run -d --name jaeger -p 6831:6831/udp -p 16686:16686 jaegertracing/all-in-one

Usage:
    # Run with Jaeger exporter (requires Jaeger running on localhost:6831)
    python run_with_jaeger.py
    
    # Then open: http://localhost:16686
    # Look for service "ghosttrack-osint" in the Jaeger UI
"""

import os
import sys
import subprocess

# Set Jaeger environment variables
os.environ['JAEGER_AGENT_HOST'] = os.getenv('JAEGER_AGENT_HOST', 'localhost')
os.environ['JAEGER_AGENT_PORT'] = os.getenv('JAEGER_AGENT_PORT', '6831')
os.environ['OTEL_EXPORTER_CONSOLE'] = os.getenv('OTEL_EXPORTER_CONSOLE', 'false')

print("=" * 60)
print("GhostTrack with Jaeger Tracing")
print("=" * 60)
print(f"\n[Config] JAEGER_AGENT_HOST = {os.environ['JAEGER_AGENT_HOST']}")
print(f"[Config] JAEGER_AGENT_PORT = {os.environ['JAEGER_AGENT_PORT']}")
print(f"\n[Next] Open Jaeger UI: http://localhost:16686")
print("[Next] Look for service 'ghosttrack-osint'\n")
print("=" * 60 + "\n")

# Run GhostTR.py with Jaeger configured
subprocess.run([sys.executable, 'GhostTR.py'])
