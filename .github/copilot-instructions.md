# GhostTrack Copilot Instructions

## Project Overview

**GhostTrack** is an OSINT (Open Source Intelligence) gathering tool that tracks and correlates information from multiple sources: IP addresses, phone numbers, and social media usernames. The tool presents a menu-driven CLI interface with color-coded terminal output.

### Architecture

The codebase follows a simple functional structure:
- **GhostTR.py**: Main CLI application with menu dispatcher and tracker functions
- **tracing_setup.py**: OpenTelemetry initialization for observability
- **requirements.txt**: Dependencies (requests, phonenumbers, OpenTelemetry packages)

### Key Components

1. **Menu System** (`options` list, `execute_option()`, `call_option()`)
   - Maps numeric choices (0-4) to tracker functions
   - Implements a loop: display menu → get input → call handler → ask to continue

2. **Tracker Functions** (IP_Track, phoneGW, TrackLu, showIP)
   - Each decorated with `@is_option` (displays banner and clears screen)
   - Use external APIs (ipwho.is for IP, phonenumbers library for phone data, HTTP GET for social media)
   - Output formatted as colored text rows using ANSI escape codes

3. **Color System** (module-level constants Bl, Re, Gr, Ye, Blu, Mage, Cy, Wh)
   - Example: `Gr = '\033[1;32m'` is bright green
   - Pattern: `f"{Wh}Label :{Gr} value"` for consistent output formatting

## Development Workflow

### Running the Tool
```
pip install -r requirements.txt
python GhostTR.py
```

### Adding a New Tracker
1. Create a function decorated with `@is_option` that takes no arguments
2. Use `input(f"...{Gr}prompt{Wh}")` for user input
3. Use `print(f"{Wh}...:{Gr} data")` for colored output
4. Add an entry to the `options` list with `num`, `text`, and `func` keys

### Extending Menu Options
The `options` list (line ~200) is the source of truth for menu items. Each option maps:
- `num`: menu number (conventionally 0 = exit, 1+ = features)
- `text`: display label
- `func`: callable with no arguments

### API Dependencies & Error Handling
- **ipwho.is**: Free IP geolocation API (fast, no key required)
- **phonenumbers library**: Local phone number parsing (no network calls; requires country code)
- **Social media URLs**: Direct HTTP GET requests to check username existence (prone to rate limits; no error handling currently)

## Tracing & Observability

### Setup
- Import `init_tracing()` and `get_tracer()` from `tracing_setup.py`
- Call `init_tracing('ghosttrack-osint')` at startup (see GhostTR.py `__main__` block)
- Get per-module tracer: `tracer = get_tracer(__name__)`

### Configuration
Tracing exports are configured via environment variables (fallback to no-op for development):
- `JAEGER_AGENT_HOST` → Jaeger exporter at that host:6831
- `OTEL_EXPORTER_OTLP_ENDPOINT` → OTLP gRPC exporter
- (none set) → in-memory buffer (no external export)

### Example: Adding Traced Spans
```python
from tracing_setup import get_tracer

tracer = get_tracer(__name__)

def tracked_operation():
    with tracer.start_as_current_span('operation_name') as span:
        span.set_attribute('target', user_input)
        # do work
```

## Conventions & Patterns

- **Input Validation**: Minimal (wrap in try-except at function level)
- **Output Format**: Consistent `{Color}Label :{Color} value` with newlines for readability
- **Function Naming**: Descriptive verbs (IP_Track, phoneGW, TrackLu, showIP)
- **Error Messages**: Red (`{Re}`) for errors, printed to stderr via `stderr.writelines()`
- **User Flow**: Tight loop with `input()` prompts; no async operations

## Known Limitations

- No input validation for malformed IPs/phone numbers (can crash on bad input)
- Social media tracker does not handle rate limiting (HTTP 429 will report "not found")
- No data persistence (all results printed to console only)
- Requires internet connectivity for external API calls

## Testing & Debugging

Run locally with Python 3.6+:
```
python GhostTR.py
```

To debug a specific tracker:
1. Modify GhostTR.py to call that function directly in `__main__`
2. Test with sample inputs (e.g., IP: 8.8.8.8, username: hunxbyts)
3. Watch traced spans via JAEGER_AGENT_HOST or OTEL_EXPORTER_OTLP_ENDPOINT

## References

- [phonenumbers library docs](https://github.com/daviddrysdale/python-phonenumbers)
- [ipwho.is API](http://ipwho.is/)
- [OpenTelemetry Python SDK](https://opentelemetry.io/docs/instrumentation/python/)
