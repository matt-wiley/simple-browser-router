# Manual Verification Checklist

This checklist is for human verification after all automated tests pass. It verifies system integration and real-world usage.

**Prerequisites:**
- ✅ All automated tests in `pytest` pass
- ✅ App bundle built successfully with `build_app.py`
- ✅ At least 2 browsers installed (e.g., Safari, Chrome, Firefox)

**Time required:** ~15 minutes

---

## Phase 1: Initial Installation (5 minutes)

### 1.1 Clean Slate Setup
```bash
# Remove any previous installations
rm -rf /Applications/URLRouter.app
rm -rf ~/Library/Application\ Support/URLRouter/

# Verify removal
ls /Applications/ | grep URLRouter
# Should return nothing
```

### 1.2 Install Application
- [ ] Copy `URLRouter.app` to `/Applications/`
- [ ] Verify app appears in `/Applications/` folder in Finder

### 1.3 Initial Launch (Gatekeeper Approval)
- [ ] Right-click `URLRouter.app` → **Open**
- [ ] Click **Open** in security dialog (if unsigned)
- [ ] App should launch briefly and exit (this is normal)
- [ ] Verify config was created:
  ```bash
  cat ~/Library/Application\ Support/URLRouter/config.yaml
  # Should show default config
  ```

**Expected:** Config directory and file created at `~/Library/Application Support/URLRouter/config.yaml`

---

## Phase 2: System Configuration (3 minutes)

### 2.1 Register as Default Browser

**macOS Ventura/Sonoma/Sequoia:**
- [ ] Open **System Settings** (not System Preferences)
- [ ] Navigate to **Desktop & Dock**
- [ ] Scroll down to **Default web browser** dropdown
- [ ] Verify **URLRouter** appears in the list
- [ ] Select **URLRouter** as default

**If URLRouter doesn't appear:**
```bash
# Force macOS to refresh app registrations
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -kill -r -domain local -domain system -domain user

# Wait 10 seconds, then check again
```

### 2.2 Verify Registration
```bash
# Check default browser setting
defaults read com.apple.LaunchServices/com.apple.launchservices.secure | grep -A 3 "LSHandlerURLScheme = http"

# Should show URLRouter's bundle ID: com.urlrouter.app
```

---

## Phase 3: Functional Testing (5 minutes)

### 3.1 Prepare Test Config

Edit the config to test specific routing:
```bash
open -e ~/Library/Application\ Support/URLRouter/config.yaml
```

Use this test configuration:
```yaml
rules:
  - domains:
      - "github.com"
      - "*.github.com"
    browser: "Google Chrome"

  - domains:
      - "apple.com"
      - "*.apple.com"
    browser: "Safari"

default_browser: "Firefox"
```

**Save and close the editor.**

### 3.2 Test from Command Line
```bash
# Test 1: Should open Chrome
open "https://github.com"

# Test 2: Should open Safari
open "https://apple.com"

# Test 3: Should open Firefox (default)
open "https://example.com"
```

- [ ] Verify each URL opens in the correct browser
- [ ] Verify URLs load completely (not just browser opens)

### 3.3 Test from Native Apps

**From Mail.app:**
- [ ] Create new email draft
- [ ] Type `https://github.com` in the body
- [ ] Cmd+Click the link
- [ ] **Verify:** Opens in Chrome

**From Messages.app:**
- [ ] Open Messages
- [ ] Send yourself: `https://apple.com`
- [ ] Click the link
- [ ] **Verify:** Opens in Safari

**From Notes.app:**
- [ ] Create new note
- [ ] Type `https://example.com`
- [ ] Click the link
- [ ] **Verify:** Opens in Firefox (default)

### 3.4 Rapid Click Test
- [ ] Create an email with 5 different links
- [ ] Quickly Cmd+Click all 5 links
- [ ] **Verify:** All open in correct browsers without errors

---

## Phase 4: Configuration Testing (2 minutes)

### 4.1 Live Config Reload
```bash
# Edit config
open -e ~/Library/Application\ Support/URLRouter/config.yaml

# Change github.com to use Safari instead of Chrome
# Save the file
```

- [ ] Test: `open "https://github.com"`
- [ ] **Verify:** Opens in Safari (new rule applied)

### 4.2 Invalid Config Handling
```bash
# Break the YAML syntax
echo "invalid: yaml: ::::" > ~/Library/Application\ Support/URLRouter/config.yaml

# Try opening a URL
open "https://github.com"
```

- [ ] **Verify:** Opens in default browser (doesn't crash)
- [ ] **Verify:** Error logged somewhere (check Console.app if needed)
- [ ] Restore valid config after test

### 4.3 Missing Config Handling
```bash
# Delete config
rm ~/Library/Application\ Support/URLRouter/config.yaml

# Open URL
open "https://github.com"
```

- [ ] **Verify:** Config is recreated from default
- [ ] **Verify:** URL opens in appropriate browser

---

## Phase 5: Edge Cases (2 minutes)

### 5.1 Special URLs
```bash
# Unicode domain
open "https://例え.jp"

# URL with parameters
open "https://github.com/search?q=test&type=code"

# URL with fragment
open "https://github.com/user/repo#readme"

# Localhost
open "http://localhost:3000"
```

- [ ] **Verify:** All URLs open without errors
- [ ] **Verify:** Full URL (with params/fragments) is passed to browser

### 5.2 Browser Not Installed

Edit config to use a browser you don't have installed:
```yaml
rules:
  - domains: ["github.com"]
    browser: "BrowserThatDoesNotExist"

default_browser: "Safari"
```

- [ ] Test: `open "https://github.com"`
- [ ] **Verify:** Falls back to default browser (Safari)
- [ ] No crash or error dialog

---

## Phase 6: Performance & Reliability (1 minute)

### 6.1 Latency Test
- [ ] Click a link in Mail.app
- [ ] **Verify:** Browser opens in under 1 second (feels instant)

### 6.2 No Background Processes
```bash
# Before clicking any links
ps aux | grep -i urlrouter | grep -v grep
# Should return nothing

# Click a link
open "https://github.com"

# Wait 5 seconds, then check again
ps aux | grep -i urlrouter | grep -v grep
# Should return nothing (no lingering processes)
```

---

## Success Criteria

All items must be checked (✅) for manual verification to pass:

- ✅ App installs via drag-and-drop
- ✅ Appears in System Settings as available browser
- ✅ Can be set as default browser
- ✅ URLs from native apps open in correct browser
- ✅ Config changes take effect immediately
- ✅ Invalid config doesn't crash (falls back gracefully)
- ✅ Missing config is recreated from default
- ✅ Special URLs (unicode, params, fragments) work
- ✅ Missing browser falls back to default
- ✅ Opens URLs in under 1 second
- ✅ No background processes remain after routing

---

## Troubleshooting

### URLRouter doesn't appear in browser list
```bash
# Refresh launch services
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -kill -r -domain local -domain system -domain user

# Reboot (if above doesn't work)
sudo reboot
```

### "URLRouter.app can't be opened"
- Right-click → Open (don't double-click)
- Go to System Settings → Privacy & Security → Allow "URLRouter"

### URLs don't route correctly
```bash
# Check logs
log stream --predicate 'process == "router.py"' --level debug

# Verify config syntax
python3 -c "import yaml; yaml.safe_load(open('/Users/$USER/Library/Application Support/URLRouter/config.yaml'))"
```

### URLs open but browser launches slowly
- This is normal for cold browser launches (first open)
- Subsequent opens should be faster

---

## Cleanup (Optional)

To uninstall after testing:
```bash
# Remove app
rm -rf /Applications/URLRouter.app

# Remove config
rm -rf ~/Library/Application\ Support/URLRouter/

# Reset default browser in System Settings
# Desktop & Dock → Default web browser → Choose another browser
```
