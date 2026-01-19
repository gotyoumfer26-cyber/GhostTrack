# GhostTrack Copilot Instructions

## Project Overview

**GhostTrack** is a Python-based OSINT (Open Source Intelligence) tool that gathers information from three sources: IP geolocation, phone number metadata, and social media username existence. It presents a menu-driven CLI with color-coded output.

## Architecture & Key Files

- **GhostTR.py**: Main CLI with menu dispatcher and four tracker functions
- **tracing_setup.py**: OpenTelemetry initialization for distributed tracing (Jaeger/OTLP)
- **run_with_jaeger.py**: Convenience script to launch with Jaeger tracing enabled

### Data Flow
1. User selects menu option (0-4)
2. Handler function acquires user input (IP/phone/username)
3. External API or library processes data (ipwho.is, phonenumbers, HTTP GET)
4. Colored output formatted and printed to console
5. Tracing spans record function calls (targets, API responses, status codes)

## Development Workflows

### Run the Tool
```bash
pip install -r requirements.txt
python GhostTR.py
```

### Run with Tracing (Requires Jaeger/OTLP Backend)
```bash
# Option 1: Docker Jaeger
docker run -d --name jaeger -p 6831:6831/udp -p 16686:16686 jaegertracing/all-in-one

# Option 2: Run with tracing script
python run_with_jaeger.py

# Then view traces at http://localhost:16686 (service: ghosttrack-osint)
```

## Code Patterns & Conventions

### 1. Adding a New Tracker Function
Pattern from IP_Track(), phoneGW(), TrackLu(), showIP():
```python
@is_option  # Decorator: clears screen, displays banner
def MyTracker():
    tracer = get_tracer(__name__)
    with tracer.start_as_current_span('my_tracker') as span:
        user_input = input(f'\n {Wh}Prompt {Gr}')
        span.set_attribute('target', user_input)
        
        # API call or processing
        result = external_api(user_input)
        span.set_attribute('status', result.status_code)
        
        # Colored output: {color}Label :{color} value
        print(f'{Wh} Field :{Gr} {result}')
```

### 2. Color System
ANSI escape codes as module-level constants (lines 17-23):
- Wh = white (labels), Gr = green (values), Re = red (errors)
- Pattern: f"{Wh}Label :{Gr} value" for consistency
- Use in input() prompts and print() statements

### 3. Menu Extension
The options list (line ~193) is the source of truth. Each entry has:
- num: Menu number (0=exit, 1+=features)
- text: Display label
- func: No-argument function to call

Order in list determines display order.

### 4. Error Handling
- TrackLu() demonstrates try-except pattern for general robustness
- Social media check: HTTP 200 = found, other status codes = not found
- Phone parser requires default_region='ID' for Indonesian numbers

### 5. Tracing Spans
All tracker functions use OpenTelemetry:
- span.set_attribute('target_ip', value) for inputs
- span.set_attribute('api_status', response.status_code) for APIs
- Span names: 'ip_track', 'phone_tracker', 'username_tracker', 'show_ip'

## External Dependencies & Integration Points

| Dependency | Purpose | Config |
|---|---|---|
| **requests** | HTTP GET for IPs/URLs | No key required; ipwho.is, ipify.org, 25 social URLs |
| **phonenumbers** | Phone metadata parsing | Requires default_region parameter |
| **OpenTelemetry** | Distributed tracing | Jaeger (UDP:6831) or OTLP (gRPC) backends |

### Tracing Environment Variables
- JAEGER_AGENT_HOST: Jaeger server (e.g., 'localhost')
- JAEGER_AGENT_PORT: UDP port (default: 6831)
- OTEL_EXPORTER_OTLP_ENDPOINT: OTLP gRPC endpoint alternative
- OTEL_EXPORTER_CONSOLE: 'true'/'false' for console output

## Known Limitations

- No input validation (malformed IP/phone number crashes)
- Social media tracker: HTTP 429 (rate limit) treated as "not found"
- No data persistence (console output only)
- Requires internet connectivity
- Phone parser may not handle all non-standard formats

## Testing & Debugging

Test with known data: IP 8.8.8.8, username hunxbyts, phone +6281xxxxxxxxx

Enable console tracing:
```bash
OTEL_EXPORTER_CONSOLE=true python GhostTR.py
```

View Jaeger traces:
```bash
docker run -d --name jaeger -p 6831:6831/udp -p 16686:16686 jaegertracing/all-in-one
python run_with_jaeger.py
# Open http://localhost:16686, search service "ghosttrack-osint"
```

## References

- [phonenumbers](https://github.com/daviddrysdale/python-phonenumbers) — Phone parsing & metadata
- [ipwho.is API](http://ipwho.is/) — IP geolocation
- [OpenTelemetry Python](https://opentelemetry.io/docs/instrumentation/python/)
- [Jaeger UI](https://www.jaegertracing.io/download/) — Trace visualization
