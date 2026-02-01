# URLRouter - Smart Browser Router for macOS

Automatically route URLs to specific browsers based on domain matching rules. Click a link, and it opens in the right browser for the job.

## Problem & Solution

**Problem:** Every link opens in your default browser, even when you want work tools in Safari, development in Chrome, and media in Firefox.

**Solution:** URLRouter acts as a smart URL handler that intercepts links and opens them in the right browser based on configurable domain patterns.

## Features

- **Domain pattern matching** with wildcards (`*.example.com`, `localhost:*`)
- **Zero background processes** - runs only when you click a link
- **Fast routing** - minimal overhead (~100ms)
- **Simple YAML configuration** - easy to read and edit
- **Reliable fallbacks** - handles missing browsers and malformed URLs gracefully
- **macOS native** - uses built-in URL handler system

## Installation

### Quick Install

1. **Download** the latest release: `URLRouter-v1.0.0.zip`
2. **Extract** and drag `URLRouter.app` to `/Applications/`
3. **First launch**: Right-click → Open → Click "Open" (to approve unsigned app)
4. **Set as default**: Safari → Settings → General → Default web browser → URLRouter
5. **Test**: Click any link!

### Build from Source

```bash
# Clone repository
git clone https://github.com/yourusername/simple-browser-router.git
cd simple-browser-router

# Set up Python environment
python3 -m venv venv
source venv/bin/activate
pip install pyyaml pytest pytest-cov

# Build the app
python build_app.py

# Copy to Applications
cp -r URLRouter.app /Applications/
```

## Configuration

URLRouter creates a config file on first run at:
```
~/Library/Application Support/URLRouter/config.yaml
```

### Example Configuration

```yaml
rules:
  # Development domains
  - domains:
      - "localhost:*"
      - "127.0.0.1:*"
      - "*.dev"
      - "*.local"
    browser: "Google Chrome"

  # Work tools
  - domains:
      - "*.notion.so"
      - "*.linear.app"
      - "*.figma.com"
    browser: "Safari"

  # Code repositories
  - domains:
      - "github.com"
      - "*.github.com"
    browser: "Firefox"

# Fallback for unmatched URLs
default_browser: "Safari"
```

### Pattern Syntax

| Pattern | Matches | Example |
|---------|---------|---------|
| `github.com` | Exact domain | `https://github.com` |
| `*.github.com` | Any subdomain | `https://gist.github.com` |
| `example.*` | Any TLD | `example.com`, `example.org` |
| `localhost:*` | Any port | `http://localhost:3000` |
| `localhost:3000` | Specific port | `http://localhost:3000` only |

### Editing Config

```bash
# Open in default editor
open ~/Library/Application\ Support/URLRouter/config.yaml

# Or edit with nano
nano ~/Library/Application\ Support/URLRouter/config.yaml
```

Changes take effect immediately on the next link click.

## Testing

The project includes comprehensive automated tests:

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=router

# Or use the test script
./test_router.sh
```

### Test Coverage

- ✅ Domain matching (exact, wildcards, ports)
- ✅ Config loading (valid, invalid, missing)
- ✅ Browser detection and fallback
- ✅ URL handling (query params, fragments, special chars)
- ✅ Integration (end-to-end routing)
- ✅ App bundle structure

## Troubleshooting

### "URLRouter.app can't be opened"

**Solution:** Right-click → Open → Click "Open" to approve the unsigned app.

Or: System Settings → Privacy & Security → scroll down → Click "Open Anyway"

### URLRouter not appearing in browser list

**Solution 1:** Relaunch Finder (Option + Right-click Finder icon → Relaunch)

**Solution 2:** Force re-register the app:
```bash
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -v -f /Applications/URLRouter.app
```

### Links still open in old browser

Make sure URLRouter is set as default in **Safari** settings (not System Settings):
1. Open Safari
2. Safari → Settings → General
3. Default web browser → URLRouter

### Config changes not working

- Check YAML syntax (indentation matters!)
- Verify the config file location: `~/Library/Application Support/URLRouter/config.yaml`
- Check for error messages: Run from terminal to see logs

```bash
/Applications/URLRouter.app/Contents/MacOS/router.py "https://github.com"
```

### Browser not found

Make sure the browser name matches exactly:
- ✅ "Google Chrome"
- ❌ "Chrome"
- ✅ "Safari"
- ✅ "Firefox"
- ✅ "Microsoft Edge"

Browsers must be in `/Applications/` or `~/Applications/`

## Uninstallation

```bash
# Remove app
rm -rf /Applications/URLRouter.app

# Remove config
rm -rf ~/Library/Application\ Support/URLRouter

# Reset default browser in Safari settings
```

## Development

### Project Structure

```
simple-browser-router/
├── router.py                  # Core routing logic
├── config.default.yaml        # Default configuration
├── build_app.py              # App bundle builder
├── tests/                    # Comprehensive test suite
│   ├── test_domain_matching.py
│   ├── test_config_loading.py
│   ├── test_browser_detection.py
│   ├── test_url_handling.py
│   ├── test_integration.py
│   └── test_app_bundle.py
├── URLRouter.app/            # Built app bundle
└── README.md
```

### Running from Terminal

```bash
# Test routing logic
python router.py "https://github.com"

# Or use the built app
/Applications/URLRouter.app/Contents/MacOS/router.py "https://github.com"
```

### Building

```bash
# Build app bundle
python build_app.py

# Build and create ZIP
python build_app.py --zip
```

## How It Works

1. **URL Registration**: App bundle's `Info.plist` registers URLRouter to handle `http://` and `https://` URLs
2. **macOS Integration**: When you click a link, macOS launches URLRouter with the URL as an argument
3. **Config Loading**: Router loads rules from `~/Library/Application Support/URLRouter/config.yaml`
4. **Pattern Matching**: URL is matched against domain patterns using wildcards
5. **Browser Launch**: Matched browser is launched via `open -a` command with the URL
6. **Fallback**: If browser not found or no match, falls back to default browser

## Requirements

- macOS 10.15+ (Catalina or newer)
- Python 3.8+ (pre-installed on macOS)
- PyYAML (bundled with app, needed only for development)

## Limitations

This is a minimal v1.0 focused on core functionality. Not included:

- ❌ Code signing / notarization
- ❌ GUI configuration editor
- ❌ Auto-updates
- ❌ Browser profile support
- ❌ Path or time-based routing
- ❌ Usage statistics

These can be added in future versions if needed.

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass: `pytest tests/ -v`
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Credits

Built with Python and macOS native APIs. No external dependencies at runtime.

---

**Questions or issues?** Open an issue on GitHub or check the troubleshooting section above.
