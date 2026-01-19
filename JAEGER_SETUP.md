# Jaeger Tracing Setup for GhostTrack

## Quick Start

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run Jaeger (Choose One)

#### Option A: Using Docker (Recommended)
```bash
docker run -d --name jaeger \
  -p 6831:6831/udp \
  -p 16686:16686 \
  jaegertracing/all-in-one:latest
```

#### Option B: Download Jaeger Binary
1. Visit https://www.jaegertracing.io/download/
2. Download the all-in-one binary for your OS
3. Extract and run: `jaeger-all-in-one`

#### Option C: Use Python with Jaeger (No External Service)
```bash
pip install jaeger-client
python run_with_jaeger.py
```

### Step 3: Run GhostTrack with Jaeger Export

#### Windows (PowerShell):
```powershell
$env:JAEGER_AGENT_HOST = "localhost"
$env:JAEGER_AGENT_PORT = "6831"
python GhostTR.py
```

#### Linux/macOS:
```bash
export JAEGER_AGENT_HOST=localhost
export JAEGER_AGENT_PORT=6831
python GhostTR.py
```

### Step 4: View Traces in Jaeger UI
Open your browser: **http://localhost:16686**

Look for service: `ghosttrack-osint`

## What Gets Traced

Every GhostTrack operation now creates spans:
- `ghosttrack-main` - Main application run
- `ip_track` - IP address lookups (captures target IP, API status)
- `phone_tracker` - Phone number parsing (captures target phone, country code)
- `username_tracker` - Social media username searches
- `show_ip` - Public IP lookup (captures your IP, API status)

## Environment Variables

| Variable | Default | Example |
|----------|---------|---------|
| `JAEGER_AGENT_HOST` | (disabled) | `localhost` |
| `JAEGER_AGENT_PORT` | `6831` | `6831` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | (disabled) | `http://localhost:4317` |
| `OTEL_EXPORTER_CONSOLE` | `true` | `false` |

**Priority order:**
1. Jaeger (if `JAEGER_AGENT_HOST` is set)
2. OTLP (if `OTEL_EXPORTER_OTLP_ENDPOINT` is set)
3. Console (default for development)

## Troubleshooting

### Traces not appearing in Jaeger UI
- Verify Jaeger is running: `http://localhost:16686` should load
- Check that `JAEGER_AGENT_HOST` is set correctly
- Look at stderr output from GhostTR.py for `[Tracing]` messages

### Console exporter output
If you see traces in console but not Jaeger, set:
```bash
export OTEL_EXPORTER_CONSOLE=false
```

### Port already in use
If port 6831 is busy, change it:
```bash
export JAEGER_AGENT_PORT=6832
```

## References
- [Jaeger Documentation](https://www.jaegertracing.io/docs/)
- [OpenTelemetry Python](https://opentelemetry.io/docs/instrumentation/python/)
