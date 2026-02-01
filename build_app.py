#!/usr/bin/env python3
"""
Build URLRouter.app bundle for macOS
"""

import os
import shutil
import stat
from pathlib import Path
import argparse


APP_NAME = "URLRouter"
BUNDLE_ID = "com.urlrouter.app"
VERSION = "1.0.0"


INFO_PLIST_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>router.py</string>
    <key>CFBundleIdentifier</key>
    <string>{bundle_id}</string>
    <key>CFBundleName</key>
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
    <key>LSBackgroundOnly</key>
    <true/>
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


def build_app_bundle(output_dir="."):
    """Build the URLRouter.app bundle."""
    output_dir = Path(output_dir).resolve()
    app_bundle = output_dir / f"{APP_NAME}.app"
    contents_dir = app_bundle / "Contents"
    macos_dir = contents_dir / "MacOS"
    resources_dir = contents_dir / "Resources"

    print(f"Building {APP_NAME}.app...")

    # Remove existing bundle if present
    if app_bundle.exists():
        print(f"Removing existing {app_bundle}")
        shutil.rmtree(app_bundle)

    # Create directory structure
    print("Creating directory structure...")
    macos_dir.mkdir(parents=True)
    resources_dir.mkdir(parents=True)

    # Copy router.py to MacOS/
    router_src = Path(__file__).parent / "router.py"
    router_dst = macos_dir / "router.py"
    print(f"Copying {router_src} to {router_dst}")
    shutil.copy2(router_src, router_dst)

    # Make router.py executable
    router_dst.chmod(router_dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    # Copy config.default.yaml to Resources/
    config_src = Path(__file__).parent / "config.default.yaml"
    config_dst = resources_dir / "config.default.yaml"
    print(f"Copying {config_src} to {config_dst}")
    shutil.copy2(config_src, config_dst)

    # Generate Info.plist
    info_plist = INFO_PLIST_TEMPLATE.format(
        bundle_id=BUNDLE_ID,
        app_name=APP_NAME,
        version=VERSION
    )
    info_plist_path = contents_dir / "Info.plist"
    print(f"Writing {info_plist_path}")
    with open(info_plist_path, 'w') as f:
        f.write(info_plist)

    print(f"\n✓ {app_bundle} created successfully!")
    print(f"\nTo install:")
    print(f"  cp -r {app_bundle} /Applications/")
    print(f"\nTo test:")
    print(f"  {macos_dir / 'router.py'} \"https://github.com\"")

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
