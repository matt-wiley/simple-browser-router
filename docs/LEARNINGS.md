# URLRouter Development Learnings

## Project Goal

Create a macOS application that:
- Registers as a default browser in System Settings
- Intercepts HTTP/HTTPS URL clicks
- Routes URLs to different browsers based on domain matching rules (configured in YAML)
- Acts as a "smart router" between browsers (e.g., work URLs → Chrome, personal → Safari, dev → Firefox)

## Journey & Iterations

### Iteration 1: Basic Python Script + Manual App Bundle
**Approach:** Created `router.py` Python script and manually built `.app` bundle structure

**What We Built:**
- Python script that matches URLs against domain rules
- YAML configuration file
- Manual `.app` bundle with Info.plist

**Issues Encountered:**
1. **Missing Dependency:** `ModuleNotFoundError: No module named 'yaml'`
   - System Python didn't have PyYAML installed
   - Users would need to manually install dependencies

**Learning:**
- Can't rely on system Python having packages installed
- Need to bundle dependencies with the app

---

### Iteration 2: Bundle PyYAML Dependencies
**Approach:** Modified `build_app.py` to download and bundle PyYAML into the app

**What We Built:**
- `bundle_pyyaml()` function that:
  - Uses pip to install PyYAML to temp directory
  - Copies `yaml` package to `Contents/Resources/lib/python/`
  - Modified `router.py` to add bundled lib to `sys.path`

**Issues Encountered:**
1. **Path detection issues:** Script couldn't find bundled library
   - Fixed by detecting if running from app bundle: `'URLRouter.app/Contents/MacOS' in str(script_path)`

**Learning:**
- ✅ Python apps can bundle dependencies by manipulating `sys.path`
- Need to detect runtime context (in bundle vs standalone) to find resources
- `sys.path.insert(0, bundled_lib_path)` loads bundled packages

---

### Iteration 3: Info.plist Configuration
**Approach:** Configure Info.plist to register as browser

**What We Built:**
```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleURLSchemes</key>
        <array>
            <string>http</string>
            <string>https</string>
        </array>
        <key>CFBundleTypeRole</key>
        <string>Viewer</string>
    </dict>
</array>
```

**Issues Encountered:**
1. **App not appearing in browser list** despite having URL schemes
2. **`LSBackgroundOnly` set to `true`** - hid app from UI
3. **Missing `CFBundleDisplayName`** - needed for UI display
4. **`CFBundleExecutable` pointed to `router.py`** - not a valid executable

**Learning:**
- ❌ `LSBackgroundOnly: true` prevents app from appearing in System Settings UI
- ✅ Need `CFBundleDisplayName` for user-facing name
- ✅ Need proper `CFBundleDocumentTypes` for HTML files
- ❌ `.py` files can't be `CFBundleExecutable` - need proper binary/wrapper

---

### Iteration 4: Shell Script Wrapper
**Approach:** Create bash wrapper as `CFBundleExecutable`

**What We Built:**
```bash
#!/bin/bash
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
exec "$DIR/router.py" "$@"
```

**Issues Encountered:**
1. **`exec format error`** when trying to launch
2. **Shell scripts don't receive Apple Events**
   - macOS sends URLs to browsers via Apple Events (`open location`), not CLI args
   - Shell scripts can't handle `GetURL` Apple Events

**Learning:**
- ❌ Simple shell wrappers work for CLI but NOT for browser registration
- ✅ **Critical:** Browsers receive URLs via **Apple Events**, not command-line arguments
- macOS uses the `open location` Apple Event to send URLs to registered handlers
- This is why Firefox, Chrome, Safari all have proper Cocoa app structures

---

### Iteration 5: AppleScript Compilation Attempts
**Approach:** Use `osacompile` to create AppleScript-based executable

**Attempt 5a: Compile to file**
```bash
osacompile -o URLRouter script.applescript
```

**Issues:**
- Creates a compiled script file, not a Mach-O executable
- Results in `exec format error` when used as `CFBundleExecutable`

**Attempt 5b: Compile to .app bundle**
```bash
osacompile -o URLRouter.app script.applescript
```

**What We Built:**
```applescript
on open location theURL
    set routerScript to (path to me as text) & "Contents:MacOS:router.py"
    set routerPath to POSIX path of routerScript
    do shell script quoted form of routerPath & " " & quoted form of theURL
end open location

on run
    display notification "URLRouter is registered" with title "URLRouter"
end run
```

**Status:** Currently testing this approach

**Learning:**
- ✅ `osacompile -o App.app` creates a **complete application bundle** with proper executable
- ✅ AppleScript's `on open location` handler receives URLs via Apple Events
- ✅ Can then call Python script from AppleScript handler
- ⚠️  Requires building on macOS (osacompile not available on Linux)

---

## Technical Learnings

### macOS Browser Registration Requirements

For an app to appear as a browser in System Settings:

1. **Proper App Bundle Structure:**
   ```
   URLRouter.app/
   ├── Contents/
   │   ├── Info.plist
   │   ├── MacOS/
   │   │   └── URLRouter (executable - NOT a .py file)
   │   └── Resources/
   ```

2. **Info.plist Keys:**
   ```xml
   CFBundleExecutable: Must point to valid Mach-O binary or AppleScript app
   CFBundleIdentifier: Unique bundle ID (com.urlrouter.app)
   CFBundleDisplayName: Name shown in UI
   CFBundleURLTypes: Array with http/https schemes
   CFBundleDocumentTypes: HTML document types
   NSPrincipalClass: NSApplication
   NSHighResolutionCapable: true
   ```

3. **Apple Events Support:**
   - App MUST handle `open location` Apple Event
   - This is THE critical requirement for browser functionality
   - Cannot be done with shell scripts alone
   - Requires:
     - AppleScript `on open location` handler, OR
     - Cocoa app with `application:openURL:` delegate method, OR
     - PyObjC app with proper NSApplication delegate

4. **Launch Services Registration:**
   ```bash
   lsregister -f /Applications/URLRouter.app
   ```

5. **No Quarantine:**
   ```bash
   xattr -r -d com.apple.quarantine /Applications/URLRouter.app
   ```

### Why Standard Approaches Failed

| Approach | Why It Failed |
|----------|---------------|
| Python script as CFBundleExecutable | macOS expects Mach-O binary, not interpreted script |
| Shell script wrapper | Can't receive Apple Events (`open location`) |
| `osacompile -o file` | Creates script file, not executable binary |
| Relying on system Python packages | User's Python may not have dependencies |
| `LSBackgroundOnly: true` | Hides app from System Settings UI |

### Critical Insight: Apple Events

**The Key Requirement We Discovered:**

When you click a link or type a URL, macOS doesn't launch your browser with the URL as a CLI argument. Instead:

1. macOS checks Launch Services database for http/https handler
2. Sends an **Apple Event** (`kInternetEventClass`, `kAEGetURL`) to the registered app
3. App's `open location` handler receives the URL
4. App processes the URL

This is why:
- ❌ Shell scripts don't work (can't receive Apple Events)
- ❌ Simple Python scripts don't work (no Apple Event handling)
- ✅ AppleScript apps work (`on open location` handler)
- ✅ Cocoa apps work (`application:openURL:` delegate)
- ✅ PyObjC apps work (if properly implemented)

---

## Current Status

### What Works ✅
- Python router logic (domain matching, browser launching)
- PyYAML bundling (app is self-contained)
- Configuration file creation
- App bundle structure
- Launch Services registration (app appears in `lsregister -dump`)
- AppleScript compilation on macOS

### What Doesn't Work ❌
- App not appearing in System Settings → Desktop & Dock → Default web browser list
- Possible reasons:
  - Code signing requirements?
  - Additional modern macOS requirements?
  - System Settings UI caching?
  - Missing Info.plist keys?

### Current Build Approach
```bash
# On macOS:
python3 build_app.py
# Creates URLRouter.app using:
# 1. osacompile to create AppleScript app bundle
# 2. Add router.py to bundle
# 3. Bundle PyYAML
# 4. Update Info.plist with URL handlers
```

---

## What To Try Next

### Option 1: Debug Why App Isn't Appearing ⭐ **Priority**

Run diagnostics to understand the current state:
```bash
./debug_browser.sh              # Comprehensive diagnostics
python3 set_default_browser.py  # Bypass UI, set programmatically
```

**Questions to Answer:**
- Does `open -a URLRouter` work?
- Does `open -a URLRouter "https://github.com"` route correctly?
- What does Console.app show about Launch Services?
- Is code signing required on modern macOS?
- Are there macOS version-specific requirements?

### Option 2: Programmatic Default Setting

Bypass System Settings UI entirely:
```python
from LaunchServices import LSSetDefaultHandlerForURLScheme
LSSetDefaultHandlerForURLScheme("http", "com.urlrouter.app")
LSSetDefaultHandlerForURLScheme("https", "com.urlrouter.app")
```

**Tools:**
- `defaultbrowser` CLI tool
- `duti` (document type utility)
- PyObjC LaunchServices framework

### Option 3: Pure PyObjC Application

Create a proper Cocoa app using PyObjC:

**Advantages:**
- Native Apple Event handling
- Proper macOS application
- No AppleScript layer

**Implementation:**
```python
from Foundation import NSObject
from AppKit import NSApplication, NSApplicationDelegate
import objc

class URLRouterDelegate(NSObject):
    def applicationWillFinishLaunching_(self, notification):
        # Register for GetURL events
        pass

    def application_openURL_(self, app, url):
        # Handle URL
        return True
```

**Build with:**
- `py2app` - packages Python apps as macOS applications
- Properly handles app lifecycle and events

### Option 4: Minimal Cocoa Stub + Python

Create tiny Swift/Objective-C app that:
- Handles Apple Events
- Calls Python router script
- Is a proper native macOS app

**Advantages:**
- Most "correct" approach
- Smallest possible binary
- Full control

**Requires:**
- Xcode
- Swift or Objective-C knowledge
- More complex build process

### Option 5: Automator Application

Create an Automator app with "Run Shell Script" action:

**Advantages:**
- Built-in Apple Event handling
- No compilation needed
- Easy to create

**Disadvantages:**
- Less control over behavior
- Automator overhead

**Can be created programmatically:**
- Automator apps are just XML workflows in .app bundles

### Option 6: Investigate Modern macOS Requirements

Research if macOS Sequoia (26.2) has new requirements:

**Potential Requirements:**
- Code signing (developer certificate)
- Notarization (Apple validation)
- Hardened runtime
- Specific entitlements
- App Sandbox compliance

**How to Check:**
```bash
# Check if major browsers are signed
codesign -dv /Applications/Safari.app
codesign -dv /Applications/Firefox.app

# Compare to URLRouter
codesign -dv /Applications/URLRouter.app
```

### Option 7: Use Existing Browser Router

Consider using/modifying existing tools:

**Existing Projects:**
- [Finicky](https://github.com/johnste/finicky) - Open source browser router
- [Browserosaurus](https://github.com/will-stone/browserosaurus) - Browser prompter
- [OpenIn](https://loshadki.app/openin/) - Commercial browser switcher

**Learn from their approach:**
- How do they handle Apple Events?
- What's their build process?
- Info.plist configuration?

---

## Key Takeaways

### For Future macOS App Development:

1. **Apple Events are fundamental** for URL/document handling
   - Can't be avoided with shell scripts
   - Requires AppleScript, Cocoa, or PyObjC

2. **Info.plist is critical** but not sufficient
   - Proper keys are necessary but not enough
   - App must actually handle the events

3. **Bundle structure matters**
   - Resources must be in correct locations
   - Executable must be proper format
   - Paths must be discovered at runtime

4. **Testing Launch Services is hard**
   - UI doesn't always reflect registration
   - May need to use APIs directly
   - `lsregister -dump` shows truth

5. **Modern macOS may require signing**
   - Unsigned apps might not appear in System Settings
   - May need Apple Developer account
   - Notarization might be required

### For This Specific Project:

**We've learned that creating a browser in macOS requires:**
- ✅ Proper app bundle (achieved)
- ✅ URL scheme registration in Info.plist (achieved)
- ✅ Apple Event handling (achieved via AppleScript)
- ✅ Launch Services registration (achieved)
- ❓ Code signing (unknown if required)
- ❓ Additional modern macOS requirements (investigating)

**Next critical step:** Run diagnostics to understand why registered app isn't selectable in UI.

---

## Resources

### Documentation
- [Info.plist Keys - Apple Developer](https://developer.apple.com/documentation/bundleresources/information-property-list)
- [CFBundleURLTypes - Apple Developer](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleurltypes)
- [Launch Services - Apple Developer](https://developer.apple.com/documentation/coreservices/launch_services)

### Similar Projects
- [Finicky](https://github.com/johnste/finicky) - Swift-based browser router
- [Choosy](https://www.choosyosx.com/) - Commercial browser picker
- [Browserosaurus](https://github.com/will-stone/browserosaurus) - Electron-based browser prompter

### Tools
- `lsregister` - Launch Services registration tool
- `defaultbrowser` - CLI for setting default browser
- `duti` - CLI for document/URL type associations
- `codesign` - Code signature verification
- `osacompile` - AppleScript compiler
- `py2app` - Python to macOS app packager

---

## Timeline

1. **Initial Python script** - Working router logic ✅
2. **Manual app bundle** - Structure created ✅
3. **PyYAML bundling** - Dependency issue solved ✅
4. **Info.plist config** - URL schemes registered ✅
5. **Shell wrapper attempt** - Failed (no Apple Events) ❌
6. **AppleScript compilation** - Proper app created ✅
7. **Launch Services registration** - App registered ✅
8. **Current state** - Registered but not selectable ⏸️
9. **Next** - Debug why not appearing, try programmatic setting ⏭️

---

*Document created: 2026-02-01*
*Status: In Progress - Debugging registration issue*
