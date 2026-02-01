"""
Test app bundle structure and Info.plist
"""

import sys
from pathlib import Path
import plistlib
import os
import stat

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_app_bundle_structure():
    """Test that app bundle has correct directory structure"""
    project_root = Path(__file__).parent.parent
    app_bundle = project_root / "URLRouter.app"

    # This test runs after build, so check if bundle exists
    if not app_bundle.exists():
        # Build the app first
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True)

    assert app_bundle.exists(), "URLRouter.app not found"
    assert (app_bundle / "Contents").exists()
    assert (app_bundle / "Contents" / "MacOS").exists()
    assert (app_bundle / "Contents" / "Resources").exists()
    assert (app_bundle / "Contents" / "Info.plist").exists()


def test_router_script_exists():
    """Test that router.py exists in MacOS directory"""
    project_root = Path(__file__).parent.parent
    router_script = project_root / "URLRouter.app" / "Contents" / "MacOS" / "router.py"

    if not router_script.exists():
        # Build first
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    assert router_script.exists(), "router.py not found in MacOS directory"


def test_router_script_executable():
    """Test that router.py is executable"""
    project_root = Path(__file__).parent.parent
    router_script = project_root / "URLRouter.app" / "Contents" / "MacOS" / "router.py"

    if not router_script.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    # Check executable bit
    st = os.stat(router_script)
    is_executable = bool(st.st_mode & stat.S_IXUSR)
    assert is_executable, "router.py is not executable"


def test_default_config_in_resources():
    """Test that default config is in Resources directory"""
    project_root = Path(__file__).parent.parent
    default_config = project_root / "URLRouter.app" / "Contents" / "Resources" / "config.default.yaml"

    if not default_config.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    assert default_config.exists(), "config.default.yaml not found in Resources"


def test_info_plist_structure():
    """Test that Info.plist has proper structure"""
    project_root = Path(__file__).parent.parent
    info_plist = project_root / "URLRouter.app" / "Contents" / "Info.plist"

    if not info_plist.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    with open(info_plist, 'rb') as f:
        plist = plistlib.load(f)

    # Check required keys
    assert 'CFBundleIdentifier' in plist
    assert 'CFBundleName' in plist
    assert 'CFBundleVersion' in plist
    assert 'CFBundleExecutable' in plist
    assert 'CFBundleURLTypes' in plist


def test_info_plist_bundle_identifier():
    """Test that bundle identifier is correct"""
    project_root = Path(__file__).parent.parent
    info_plist = project_root / "URLRouter.app" / "Contents" / "Info.plist"

    if not info_plist.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    with open(info_plist, 'rb') as f:
        plist = plistlib.load(f)

    assert plist['CFBundleIdentifier'] == 'com.urlrouter.app'
    assert plist['CFBundleName'] == 'URLRouter'


def test_info_plist_url_schemes():
    """Test that Info.plist includes http and https URL schemes"""
    project_root = Path(__file__).parent.parent
    info_plist = project_root / "URLRouter.app" / "Contents" / "Info.plist"

    if not info_plist.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    with open(info_plist, 'rb') as f:
        plist = plistlib.load(f)

    url_types = plist['CFBundleURLTypes']
    assert len(url_types) > 0

    # Find the URL schemes
    schemes = []
    for url_type in url_types:
        if 'CFBundleURLSchemes' in url_type:
            schemes.extend(url_type['CFBundleURLSchemes'])

    assert 'http' in schemes
    assert 'https' in schemes


def test_info_plist_executable_name():
    """Test that executable name is correct"""
    project_root = Path(__file__).parent.parent
    info_plist = project_root / "URLRouter.app" / "Contents" / "Info.plist"

    if not info_plist.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    with open(info_plist, 'rb') as f:
        plist = plistlib.load(f)

    assert plist['CFBundleExecutable'] == 'router.py'


def test_bundle_version_format():
    """Test that bundle version has correct format"""
    project_root = Path(__file__).parent.parent
    info_plist = project_root / "URLRouter.app" / "Contents" / "Info.plist"

    if not info_plist.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    with open(info_plist, 'rb') as f:
        plist = plistlib.load(f)

    version = plist.get('CFBundleVersion', '')
    assert version != ''
    # Should be something like "1.0.0"
    parts = version.split('.')
    assert len(parts) >= 1


def test_built_app_can_execute():
    """Test that built app router.py can be executed"""
    project_root = Path(__file__).parent.parent
    router_script = project_root / "URLRouter.app" / "Contents" / "MacOS" / "router.py"

    if not router_script.exists():
        import subprocess
        build_script = project_root / "build_app.py"
        subprocess.run([sys.executable, str(build_script)], check=True, capture_output=True)

    # Try to execute with --help or no args to check it runs
    import subprocess
    result = subprocess.run(
        [str(router_script)],
        capture_output=True,
        text=True
    )

    # Should print usage and exit with code 1 (no URL provided)
    assert result.returncode == 1
    assert "Usage:" in result.stderr or "URL" in result.stderr
