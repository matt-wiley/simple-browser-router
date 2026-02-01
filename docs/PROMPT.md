# URLRouter - Project Goal & Success Criteria

## Primary Directives

- **!! IMPORTANT** You are running autonomously. 
- **!! IMPORTANT** Do not ask what to do next, or for permissions. 
- **!! IMPORTANT** Work the problem until the success criteria have been met. 
- **!! IMPORTANT** Do not wait for human interaction at any point.

## Goal

Build a lightweight macOS app that automatically routes URLs to specific browsers based on domain matching rules.

**Problem it solves:** Clicking a link always opens your default browser, even when you want different browsers for different contexts (work tools in Safari, development in Chrome, media in Firefox).

**Solution:** A simple URL handler app that intercepts links and opens them in the right browser based on configurable rules.

## Success Criteria

The project is complete when all automated tests pass:

### 1. Core Functionality
- ✅ Domain pattern matching works with wildcards (`*.example.com`, `localhost:*`)
- ✅ Unmatched URLs fall back to the default browser
- ✅ Routing logic completes quickly (minimal overhead)
- ✅ Browser is launched with correct URL arguments

### 2. Configuration
- ✅ Config file is created automatically on first run
- ✅ Config is loaded from `~/Library/Application Support/URLRouter/config.yaml`
- ✅ Invalid config doesn't crash the app (falls back to defaults)
- ✅ YAML parsing handles all test cases correctly

### 3. App Bundle Structure
- ✅ App bundle has correct directory structure
- ✅ Info.plist is properly formatted with URL handler registration
- ✅ Router script is executable
- ✅ Default config is bundled in Resources/

### 4. Reliability
- ✅ Handles malformed URLs gracefully
- ✅ Falls back to default browser if specified browser isn't installed
- ✅ Processes exit cleanly (no zombie processes)

## Automated Verification

Run the automated test suite to verify all functionality:

```bash
# Run all automated tests
python -m pytest tests/ -v

# Or run the test script
./test_router.sh
```

### Test Coverage Required

#### 1. Domain Matching Tests
- Exact match: `github.com` matches `https://github.com/repo`
- Wildcard subdomain: `*.dev` matches `https://api.dev/endpoint`
- Wildcard TLD: `example.*` matches `https://example.com`
- Port matching: `localhost:*` matches `http://localhost:3000`
- Port specific: `localhost:3000` matches only that port
- No match: Falls back to default browser

#### 2. Config Loading Tests
- Load valid YAML config successfully
- Handle missing config file (create from default)
- Handle invalid YAML syntax (use defaults, log error)
- Handle empty rules array (use default browser)
- Handle missing default_browser key (use system default)

#### 3. Browser Detection Tests
- Find browser in `/Applications/`
- Find browser in `/Applications/Utilities/`
- Find browser in `~/Applications/`
- Handle browser not found (fallback to default)
- Return correct `.app` bundle path

#### 4. URL Handling Tests
- Valid HTTP URLs
- Valid HTTPS URLs
- URLs with query parameters
- URLs with fragments (#anchor)
- URLs with unicode characters
- Very long URLs (2000+ characters)
- Malformed URLs (missing protocol, invalid format)
- URLs with special characters (spaces, etc.)

#### 5. Integration Tests
- End-to-end: URL → config load → domain match → browser launch
- Config changes are picked up on next invocation
- Multiple rapid invocations don't conflict
- First run creates config directory and file
- Missing Resources/config.default.yaml is handled gracefully

#### 6. App Bundle Tests
- Verify `Info.plist` structure and required keys
- Verify CFBundleURLTypes includes http and https
- Verify executable permissions on router script
- Verify bundle identifier format
- Verify Resources directory contains default config

## Development Workflow

```bash
# 1. Set up development environment
python3 -m venv venv
source venv/bin/activate
pip install pyyaml pytest

# 2. Implement core router.py
# Test from command line as you develop
python router.py "https://github.com"

# 3. Write tests as you implement features
# tests/test_domain_matching.py
# tests/test_config_loading.py
# tests/test_browser_detection.py
# tests/test_url_handling.py
# tests/test_integration.py

# 4. Run automated tests
python -m pytest tests/ -v --cov=router

# 5. Build app bundle
python build_app.py

# 6. Test built app from command line
./URLRouter.app/Contents/MacOS/router.py "https://github.com"

# 7. Run automated tests against built app
python -m pytest tests/ -v --built-app

# 8. Manual verification (see MANUAL_VERIFICATION.md)
```

## Implementation Details

For detailed architecture, file structure, and implementation tasks, see [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md).

## Next Steps After Automation

Once all automated tests pass, proceed to [MANUAL_VERIFICATION.md](./MANUAL_VERIFICATION.md) for human verification of system integration and real-world usage.

## Out of Scope

These are explicitly NOT required for v1.0:
- Code signing / notarization
- GUI configuration editor
- Auto-updates
- Browser profile support
- Path or time-based routing
- Statistics or usage tracking

Keep it simple. Get the core working first.
