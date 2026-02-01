#!/bin/bash
# Diagnostic script to check URLRouter registration

echo "=== URLRouter Diagnostics ==="
echo ""

echo "1. Checking if app exists:"
ls -la /Applications/URLRouter.app 2>&1

echo ""
echo "2. Checking Info.plist:"
plutil -lint /Applications/URLRouter.app/Contents/Info.plist 2>&1

echo ""
echo "3. Checking CFBundleIdentifier:"
defaults read /Applications/URLRouter.app/Contents/Info.plist CFBundleIdentifier 2>&1

echo ""
echo "4. Checking CFBundleExecutable:"
defaults read /Applications/URLRouter.app/Contents/Info.plist CFBundleExecutable 2>&1

echo ""
echo "5. Checking if executable exists and is executable:"
ls -la /Applications/URLRouter.app/Contents/MacOS/URLRouter 2>&1

echo ""
echo "6. Checking URL schemes:"
defaults read /Applications/URLRouter.app/Contents/Info.plist CFBundleURLTypes 2>&1

echo ""
echo "7. Checking Launch Services registration:"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -A 20 "URLRouter" 2>&1

echo ""
echo "8. Checking what handles http URLs:"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -dump | grep -i "bindings.*http:" | head -5 2>&1

echo ""
echo "9. Trying to open the app:"
open -a URLRouter 2>&1
echo "Result: $?"

echo ""
echo "10. Checking extended attributes:"
xattr -l /Applications/URLRouter.app 2>&1

echo ""
echo "11. Check if app is in quarantine:"
xattr -p com.apple.quarantine /Applications/URLRouter.app 2>&1
if [ $? -eq 0 ]; then
    echo "WARNING: App is quarantined!"
else
    echo "OK: Not quarantined"
fi

echo ""
echo "=== End Diagnostics ==="
