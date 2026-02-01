# Browser Router Implementation Plan - macOS Personal Use

## Project Overview

**Goal:** Automatically route URLs to specific browsers based on domain matching rules.

**Approach:** Simple Python app bundle that acts as a URL handler. No background servers, no browser extensions.

---

## Technical Architecture

```
URLRouter.app/
├── Contents/
│   ├── Info.plist              # App metadata & URL handler registration
│   ├── MacOS/
│   │   └── router.py           # Main routing logic (~100 lines)
│   └── Resources/
│       └── config.default.yaml # Default routing rules
├── build_app.py                # Generates the .app bundle
└── README.md                   # Setup instructions

Config file location (created on first run):
~/Library/Application Support/URLRouter/config.yaml
```

**Dependencies:**
- Python 3.8+ (pre-installed on macOS)
- PyYAML for config parsing

**Platform:** macOS 15+ (Sequoia and newer)

---

## Implementation Tasks

### 1. Core Routing Logic (`router.py`) - 3 hours

**Functions needed:**
```python
def load_config() -> dict
    # Load from ~/Library/Application Support/URLRouter/config.yaml
    # Create from default if doesn't exist

def match_domain(url: str, rules: list) -> str
    # Match URL against domain patterns
    # Support wildcards: *.example.com, localhost:*

def find_browser(browser_name: str) -> str
    # Return path to browser app
    # Check: /Applications/, /Applications/Utilities/, ~/Applications/

def launch_browser(browser_path: str, url: str) -> None
    # Open browser with URL using subprocess

def main()
    # Get URL from command line args
    # Find matching rule → launch browser
    # Fallback to default if no match
```

**Error handling:**
- Missing config → create from default
- Browser not found → try default browser
- Invalid URL → log and exit

---

### 2. Configuration System (`config.default.yaml`) - 1 hour

```yaml
rules:
  # Development
  - domains:
      - "localhost:*"
      - "*.dev"
      - "*.local"
    browser: "Google Chrome"
  
  # Work tools
  - domains:
      - "*.notion.so"
      - "*.linear.app"
      - "*.figma.com"
    browser: "Safari"
  
  # Media
  - domains:
      - "youtube.com"
      - "*.netflix.com"
    browser: "Firefox"

default_browser: "Safari"
```

**Config location logic:**
```python
CONFIG_DIR = Path.home() / "Library" / "Application Support" / "URLRouter"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

# On first run:
# 1. Create directory if needed
# 2. Copy config.default.yaml from bundle to CONFIG_FILE
```

**To edit config:**
```bash
open ~/Library/Application\ Support/URLRouter/config.yaml
```

---

### 3. App Bundle Builder (`build_app.py`) - 2 hours

**What it does:**
1. Creates `URLRouter.app/` directory structure
2. Generates `Info.plist` with URL handler registration
3. Copies `router.py` to `MacOS/` (make executable)
4. Copies `config.default.yaml` to `Resources/`
5. Creates ZIP file for distribution

**Info.plist essentials:**
```xml
<key>CFBundleIdentifier</key>
<string>com.urlrouter.app</string>

<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>http</string>
            <string>https</string>
        </array>
    </dict>
</array>
```

**Optional:** Simple icon (can use emoji or solid color placeholder)

---

### 4. Documentation (`README.md`) - 1 hour

**Sections:**
1. **Installation**
   - Extract ZIP
   - Drag to /Applications/
   - Right-click → Open (approve unsigned app)
   - Set as default browser in Safari settings

2. **Configuration**
   - Where config file lives
   - How to edit it
   - Example rules
   - Wildcard syntax

3. **Troubleshooting**
   - "Can't be opened" → Security & Privacy settings
   - "Not appearing in browser list" → Relaunch Finder or run `lsregister`
   - Edit config without breaking YAML syntax

4. **Uninstall**
   - Delete app from /Applications/
   - Delete `~/Library/Application Support/URLRouter/`
   - Reset default browser in Safari

---

## Testing

### Basic Tests
- [ ] Launch from Terminal: `./URLRouter.app/Contents/MacOS/router.py "https://github.com"`
- [ ] Click link in Mail.app
- [ ] Click link in Slack
- [ ] Click link in Messages
- [ ] Open multiple URLs rapidly

### Config Tests
- [ ] Valid YAML with various rules
- [ ] Invalid YAML (should use default browser, not crash)
- [ ] Empty rules (should use default)
- [ ] Wildcard matching: `*.example.com`, `example.*`, `*`
- [ ] Browser not installed (should fallback)

### Edge Cases
- [ ] First run (creates config directory)
- [ ] Config file deleted (recreates from default)
- [ ] Malformed URLs
- [ ] URLs with unicode/special characters
- [ ] Very long URLs

---

## Installation Flow

```
1. Download URLRouter-v1.0.0.zip
   ↓
2. Unzip and drag URLRouter.app to /Applications/
   ↓
3. Right-click → Open → Click "Open" (approve unsigned)
   ↓
4. Safari → Settings → General → Default web browser → URLRouter
   ↓
5. Click any link to test
   ↓
6. (Optional) Edit ~/Library/Application Support/URLRouter/config.yaml
```

---

## Timeline

| Task | Time |
|------|------|
| router.py - core logic | 3 hours |
| Config system + default rules | 1 hour |
| build_app.py script | 2 hours |
| README documentation | 1 hour |
| Testing | 2 hours |
| **Total** | **9 hours** |

---

## Build & Package

```bash
# Development
python3 -m venv venv
source venv/bin/activate
pip install pyyaml

# Build
python build_app.py

# Test locally
./URLRouter.app/Contents/MacOS/router.py "https://example.com"

# Install
cp -r URLRouter.app /Applications/

# Create ZIP for sharing
python build_app.py --zip
# → Creates URLRouter-v1.0.0.zip
```

---

## What's NOT Included

This is intentionally minimal for personal use. NOT included:
- ❌ Code signing / notarization
- ❌ DMG installer
- ❌ GUI for config editing
- ❌ Auto-updates
- ❌ Usage analytics
- ❌ Browser profile support
- ❌ Path-based routing
- ❌ Time-based rules

Any of these can be added later if needed.

---

## Success = It Just Works

- ✅ Opens URLs in the right browser
- ✅ Easy to install (drag & drop)
- ✅ Easy to configure (edit YAML file)
- ✅ Fast (< 500ms to route)
- ✅ Reliable (no crashes, good fallbacks)
- ✅ Stays out of the way (no background processes)

---

## Getting Started

**First milestone:** Working `router.py` that can be tested from Terminal before building the full app bundle.

```bash
# Test routing logic first
python router.py "https://github.com"
# Should print: Launching Google Chrome with https://github.com
```

Once that works, build the app bundle and test system integration.