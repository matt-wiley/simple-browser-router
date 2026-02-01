# URLRouter Installation Instructions

## What Was Fixed

The app now **bundles PyYAML** internally, so users don't need to install any dependencies. The build process automatically:
1. Downloads PyYAML using pip
2. Copies it into `URLRouter.app/Contents/Resources/lib/python/`
3. Updates `router.py` to load the bundled library

## Installing on Your Mac

### Step 1: Copy the New Build to /Applications

```bash
# From your project directory:
cd ~/Repospace/com/github/matt-wiley/simple-browser-router

# Remove the old app (if exists)
rm -rf /Applications/URLRouter.app

# Remove old config (optional - fresh start)
rm -rf ~/Library/Application\ Support/URLRouter/

# Copy the new bundled version
cp -r URLRouter.app /Applications/
```

### Step 2: Remove Quarantine Flag

macOS adds a quarantine flag to downloaded/copied apps. Remove it:

```bash
# Remove quarantine from the entire app
sudo xattr -r -d com.apple.quarantine /Applications/URLRouter.app

# Make sure it's executable
chmod +x /Applications/URLRouter.app/Contents/MacOS/router.py
```

### Step 3: Test Direct Execution

Before setting it as default browser, test that it works:

```bash
# This should create the config file
/Applications/URLRouter.app/Contents/MacOS/router.py "https://github.com"
```

**Expected output:**
```
Created default config at /Users/yourname/Library/Application Support/URLRouter/config.yaml
```

Then it will try to open Safari with the URL. If Safari opens, great! If you get an error about browser not found, that's OK - the config was still created.

### Step 4: Verify Config Was Created

```bash
cat ~/Library/Application\ Support/URLRouter/config.yaml
```

You should see your configuration with rules for routing domains to browsers.

### Step 5: Register Launch Services

Force macOS to recognize the app as a browser:

```bash
# Kill and refresh Launch Services
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -kill -r -domain local -domain system -domain user

# Wait a few seconds
sleep 5
```

### Step 6: Set as Default Browser

#### Option A: Safari Settings (Recommended)
1. Open **Safari**
2. Safari → Settings (or Preferences)
3. General tab
4. "Default web browser" dropdown
5. Select **URLRouter**

#### Option B: System Settings
1. Open **System Settings**
2. Desktop & Dock
3. Scroll down to "Default web browser"
4. Select **URLRouter**

**Note:** If URLRouter doesn't appear in the list:
- Reboot your Mac
- Or try running the lsregister command again
- Or try opening the app once with `open -a URLRouter`

### Step 7: Test URL Routing

```bash
# Test from command line
open "https://github.com"
```

The URL should open in the browser specified in your config (default: Safari).

## Troubleshooting

### Issue: "URLRouter.app can't be opened"
**Solution:**
```bash
sudo xattr -r -d com.apple.quarantine /Applications/URLRouter.app
```

### Issue: "No module named 'yaml'"
**Solution:** This means you're using an old version without bundled PyYAML. Rebuild:
```bash
cd ~/Repospace/com/github/matt-wiley/simple-browser-router
./venv/bin/python build_app.py
cp -r URLRouter.app /Applications/
```

### Issue: URLRouter doesn't appear in browser list
**Solution:**
```bash
# Refresh Launch Services
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -kill -r -domain local -domain system -domain user

# Reboot if still doesn't appear
sudo reboot
```

### Issue: Config file not created
**Solution:** Run directly to see errors:
```bash
/Applications/URLRouter.app/Contents/MacOS/router.py "https://github.com" 2>&1
```

### Issue: Links open in wrong browser
**Solution:** Check your config:
```bash
# View config
cat ~/Library/Application\ Support/URLRouter/config.yaml

# Edit config
open -e ~/Library/Application\ Support/URLRouter/config.yaml
```

## Verify Bundle Structure

Check that PyYAML is bundled:

```bash
ls -la /Applications/URLRouter.app/Contents/Resources/lib/python/yaml/
```

You should see the yaml package files.

## Configuration

Edit your routing rules:

```bash
open -e ~/Library/Application\ Support/URLRouter/config.yaml
```

Example configuration:
```yaml
rules:
  # Development
  - domains:
      - "localhost:*"
      - "127.0.0.1:*"
      - "*.dev"
    browser: "Google Chrome"

  # Work
  - domains:
      - "*.notion.so"
      - "*.linear.app"
    browser: "Safari"

  # Code
  - domains:
      - "github.com"
      - "*.github.com"
    browser: "Firefox"

default_browser: "Safari"
```

Changes take effect immediately on the next link click.

## Uninstall

```bash
# Remove app
rm -rf /Applications/URLRouter.app

# Remove config
rm -rf ~/Library/Application\ Support/URLRouter/

# Reset default browser in Safari or System Settings
```

---

## For Developers: Building from Source

If you make changes and want to rebuild:

```bash
cd ~/Repospace/com/github/matt-wiley/simple-browser-router

# Activate venv
source venv/bin/activate

# Build with bundled PyYAML
python build_app.py

# Copy to Applications
cp -r URLRouter.app /Applications/

# Remove quarantine
sudo xattr -r -d com.apple.quarantine /Applications/URLRouter.app
```

The build process automatically bundles PyYAML, so end users don't need to install anything.
