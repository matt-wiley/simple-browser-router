#!/usr/bin/env python3
"""
Build URLRouter.app bundle for macOS
"""

import os
import shutil
import stat
from pathlib import Path
import argparse
import subprocess
import tempfile
import sys


APP_NAME = "URLRouter"
BUNDLE_ID = "com.urlrouter.app"
VERSION = "1.0.0"


INFO_PLIST_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>URLRouter</string>
    <key>CFBundleIdentifier</key>
    <string>{bundle_id}</string>
    <key>CFBundleName</key>
    <string>{app_name}</string>
    <key>CFBundleDisplayName</key>
    <string>{app_name}</string>
    <key>CFBundleVersion</key>
    <string>{version}</string>
    <key>CFBundleShortVersionString</key>
    <string>{version}</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleSignature</key>
    <string>????</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.15</string>
    <key>NSPrincipalClass</key>
    <string>NSApplication</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>CFBundleDocumentTypes</key>
    <array>
        <dict>
            <key>CFBundleTypeRole</key>
            <string>Viewer</string>
            <key>CFBundleTypeName</key>
            <string>HTML Document</string>
            <key>CFBundleTypeExtensions</key>
            <array>
                <string>html</string>
                <string>htm</string>
            </array>
            <key>LSItemContentTypes</key>
            <array>
                <string>public.html</string>
            </array>
        </dict>
        <dict>
            <key>CFBundleTypeRole</key>
            <string>Viewer</string>
            <key>CFBundleTypeName</key>
            <string>URL</string>
            <key>CFBundleTypeExtensions</key>
            <array>
                <string>url</string>
            </array>
        </dict>
    </array>
    <key>CFBundleURLTypes</key>
    <array>
        <dict>
            <key>CFBundleURLName</key>
            <string>Web URL</string>
            <key>CFBundleURLSchemes</key>
            <array>
                <string>http</string>
                <string>https</string>
            </array>
            <key>CFBundleTypeRole</key>
            <string>Viewer</string>
        </dict>
    </array>
</dict>
</plist>
"""

# AppleScript application that handles Apple Events (GetURL)
# When compiled with osacompile -o App.app, this creates a full app bundle
APPLESCRIPT_SOURCE = """-- URLRouter AppleScript Application
-- Handles URL open events and routes them to the Python router

on open location theURL
    -- This handler is called when a URL is opened with this app
    -- Get the path to our Python router script
    set appPath to path to me
    tell application "Finder"
        set appFolder to container of appPath as text
        set contentsFolder to appFolder & "Contents:"
        set macosFolder to contentsFolder & "MacOS:"
        set routerScript to macosFolder & "router.py"
    end tell

    -- Convert to POSIX path and execute
    set routerPosix to POSIX path of routerScript
    do shell script quoted form of routerPosix & " " & quoted form of theURL
end open location

on run
    -- Called when app is launched directly (not via URL)
    display notification "URLRouter is registered as a browser. Click any link to use it." with title "URLRouter"
end run
"""


def update_info_plist(plist_path):
    """
    Update the Info.plist created by osacompile with our custom keys.
    osacompile creates a basic plist, we need to add URL handlers, document types, etc.
    """
    import plistlib

    # Read existing plist
    with open(plist_path, 'rb') as f:
        plist = plistlib.load(f)

    # Update/add our custom keys
    plist.update({
        'CFBundleIdentifier': BUNDLE_ID,
        'CFBundleName': APP_NAME,
        'CFBundleDisplayName': APP_NAME,
        'CFBundleVersion': VERSION,
        'CFBundleShortVersionString': VERSION,
        'NSHighResolutionCapable': True,
        'NSPrincipalClass': 'NSApplication',
        'LSMinimumSystemVersion': '10.15',

        # Document types (HTML files)
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeRole': 'Viewer',
                'CFBundleTypeName': 'HTML Document',
                'CFBundleTypeExtensions': ['html', 'htm'],
                'LSItemContentTypes': ['public.html']
            },
            {
                'CFBundleTypeRole': 'Viewer',
                'CFBundleTypeName': 'URL',
                'CFBundleTypeExtensions': ['url']
            }
        ],

        # URL types (http/https)
        'CFBundleURLTypes': [
            {
                'CFBundleURLName': 'Web URL',
                'CFBundleURLSchemes': ['http', 'https'],
                'CFBundleTypeRole': 'Viewer'
            }
        ]
    })

    # Write updated plist
    with open(plist_path, 'wb') as f:
        plistlib.dump(plist, f)

    print(f"  ✓ Updated Info.plist with URL handlers and document types")


def bundle_pyyaml(resources_dir):
    """
    Install PyYAML to a temp location and copy it into the app bundle.
    This makes the app self-contained without requiring users to install dependencies.
    """
    print("\nBundling PyYAML...")

    # Create a temporary directory for pip install
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Install PyYAML to temp directory
        print(f"  Installing PyYAML to temporary location...")
        try:
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '--target', str(temp_path), 'pyyaml'],
                check=True,
                capture_output=True,
                timeout=60
            )
        except subprocess.CalledProcessError as e:
            print(f"  Warning: Failed to install PyYAML: {e.stderr.decode()}")
            print(f"  App will require users to install PyYAML manually")
            return False

        # Find the yaml package in the temp directory
        yaml_package = temp_path / 'yaml'
        if not yaml_package.exists():
            # Sometimes it's in a subdirectory
            for item in temp_path.iterdir():
                if item.is_dir() and (item / 'yaml').exists():
                    yaml_package = item / 'yaml'
                    break

        if not yaml_package.exists():
            print(f"  Warning: Could not find yaml package after install")
            return False

        # Copy yaml package to Resources/lib/
        lib_dir = resources_dir / "lib" / "python"
        lib_dir.mkdir(parents=True, exist_ok=True)

        dest_yaml = lib_dir / 'yaml'
        print(f"  Copying yaml package to {dest_yaml}")
        shutil.copytree(yaml_package, dest_yaml)

        # Also copy _yaml.cpython-*.so files if they exist
        for so_file in temp_path.glob('_yaml*.so'):
            shutil.copy2(so_file, lib_dir)
            print(f"  Copying {so_file.name}")

        # Copy PyYAML metadata
        for metadata_dir in temp_path.glob('PyYAML-*.dist-info'):
            dest_metadata = lib_dir / metadata_dir.name
            shutil.copytree(metadata_dir, dest_metadata)

        print(f"  ✓ PyYAML bundled successfully")
        return True


def build_app_bundle(output_dir="."):
    """Build the URLRouter.app bundle using AppleScript."""
    output_dir = Path(output_dir).resolve()
    app_bundle = output_dir / f"{APP_NAME}.app"

    print(f"Building {APP_NAME}.app...")

    # Check if osacompile is available
    if not shutil.which('osacompile'):
        print("ERROR: osacompile not found!")
        print("This build script must be run on macOS.")
        print("osacompile is required to create a proper browser app.")
        sys.exit(1)

    # Remove existing bundle if present
    if app_bundle.exists():
        print(f"Removing existing {app_bundle}")
        shutil.rmtree(app_bundle)

    # Create AppleScript source file
    applescript_file = output_dir / "urlrouter.applescript"
    print(f"Creating AppleScript source...")
    with open(applescript_file, 'w') as f:
        f.write(APPLESCRIPT_SOURCE)

    # Compile AppleScript into a full application bundle
    print(f"Compiling AppleScript application...")
    try:
        result = subprocess.run(
            ['osacompile', '-o', str(app_bundle), str(applescript_file)],
            check=True,
            capture_output=True,
            text=True
        )
        print(f"  ✓ Created AppleScript application bundle")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Failed to compile AppleScript:")
        print(e.stderr)
        sys.exit(1)
    finally:
        # Clean up source file
        if applescript_file.exists():
            applescript_file.unlink()

    # Now we have a complete .app bundle created by osacompile
    # Add our Python router and resources to it
    contents_dir = app_bundle / "Contents"
    macos_dir = contents_dir / "MacOS"
    resources_dir = contents_dir / "Resources"

    # Copy router.py to MacOS/
    router_src = Path(__file__).parent / "router.py"
    router_dst = macos_dir / "router.py"
    print(f"Adding {router_src.name} to bundle...")
    shutil.copy2(router_src, router_dst)
    router_dst.chmod(router_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    # Copy config.default.yaml to Resources/
    config_src = Path(__file__).parent / "config.default.yaml"
    config_dst = resources_dir / "config.default.yaml"
    print(f"Adding {config_src.name} to bundle...")
    shutil.copy2(config_src, config_dst)

    # Bundle PyYAML dependency
    bundle_pyyaml(resources_dir)

    # Update Info.plist with our custom keys
    # osacompile creates a basic Info.plist, we need to enhance it
    print(f"Updating Info.plist...")
    update_info_plist(contents_dir / "Info.plist")

    print(f"\n✓ {app_bundle} created successfully!")
    print(f"\nTo install:")
    print(f"  cp -r {app_bundle} /Applications/")
    print(f"  sudo xattr -r -d com.apple.quarantine /Applications/{APP_NAME}.app")
    print(f"\nTo test:")
    print(f"  open -a {APP_NAME}")
    print(f"  open 'https://github.com'  # Should use URLRouter")

    return app_bundle


def create_zip(app_bundle):
    """Create a ZIP file of the app bundle for distribution."""
    import zipfile

    app_bundle = Path(app_bundle)
    zip_name = f"{APP_NAME}-v{VERSION}.zip"
    zip_path = app_bundle.parent / zip_name

    print(f"\nCreating {zip_name}...")

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(app_bundle):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(app_bundle.parent)
                zipf.write(file_path, arcname)

    print(f"✓ {zip_path} created successfully!")
    return zip_path


def main():
    parser = argparse.ArgumentParser(description="Build URLRouter.app bundle")
    parser.add_argument('--output', '-o', default='.',
                        help='Output directory (default: current directory)')
    parser.add_argument('--zip', action='store_true',
                        help='Create a ZIP file for distribution')

    args = parser.parse_args()

    # Build app bundle
    app_bundle = build_app_bundle(args.output)

    # Create ZIP if requested
    if args.zip:
        create_zip(app_bundle)


if __name__ == '__main__':
    main()
