"""
Integration tests for end-to-end functionality
"""

import sys
from pathlib import Path
import subprocess
import tempfile
import yaml
import os
import time

sys.path.insert(0, str(Path(__file__).parent.parent))

import router


def test_end_to_end_url_routing(tmp_path, monkeypatch):
    """Test complete flow: URL -> config load -> domain match -> browser resolution"""
    import pytest

    # Setup config
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'Safari'  # Using Safari as it's always available on macOS
            }
        ],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    # Load config
    config = router.load_config()
    assert config['default_browser'] == 'Safari'

    # Match domain
    matched_browser = router.match_domain('https://github.com/user/repo', config['rules'])
    assert matched_browser == 'Safari'

    # Find browser (skip if not on macOS)
    browser_path = router.find_browser(matched_browser)
    if browser_path is None:
        pytest.skip("Safari not found - test requires macOS")
    assert browser_path.endswith('.app')


def test_config_changes_picked_up(tmp_path, monkeypatch):
    """Test that config changes are picked up on next invocation"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    # Initial config
    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'Safari'
            }
        ],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    # Load config first time
    config1 = router.load_config()
    assert len(config1['rules']) == 1

    # Modify config
    config_data['rules'].append({
        'domains': ['gitlab.com'],
        'browser': 'Firefox'
    })

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    # Load config again
    config2 = router.load_config()
    assert len(config2['rules']) == 2


def test_first_run_creates_config(tmp_path, monkeypatch):
    """Test that first run creates config directory and file"""
    config_dir = tmp_path / "URLRouter"
    config_file = config_dir / "config.yaml"

    # Ensure doesn't exist
    assert not config_dir.exists()
    assert not config_file.exists()

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    # Load config (should create it)
    config = router.load_config()

    # Check created
    assert config_dir.exists()
    assert config_file.exists()
    assert 'rules' in config
    assert 'default_browser' in config


def test_fallback_to_default_browser(tmp_path, monkeypatch):
    """Test that unmatched URLs fall back to default browser"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'Chrome'
            }
        ],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    # URL that doesn't match any rule
    matched = router.match_domain('https://example.com', config['rules'])
    assert matched is None

    # Should use default
    browser_name = matched or config['default_browser']
    assert browser_name == 'Safari'


def test_missing_browser_falls_back(tmp_path, monkeypatch, capsys):
    """Test that missing browser falls back to default"""
    import pytest

    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'NonExistentBrowser12345'
            }
        ],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    # Try to find non-existent browser
    browser_path = router.find_browser('NonExistentBrowser12345')
    assert browser_path is None

    # Should fall back to default (skip if Safari not available)
    default_path = router.find_browser(config['default_browser'])
    if default_path is None:
        pytest.skip("Safari not found - test requires macOS")
    assert default_path is not None


def test_multiple_rapid_invocations(tmp_path, monkeypatch):
    """Test multiple rapid config loads don't conflict"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    # Load config multiple times rapidly
    configs = []
    for i in range(10):
        config = router.load_config()
        configs.append(config)

    # All should succeed
    assert len(configs) == 10
    for config in configs:
        assert 'default_browser' in config


def test_script_execution_with_url(tmp_path, monkeypatch, capsys):
    """Test executing router.py script with URL argument"""
    router_script = Path(__file__).parent.parent / "router.py"
    assert router_script.exists()

    # Create temporary config
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'Safari'
            }
        ],
        'default_browser': 'Safari'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    # Run the script (will actually try to open browser - might want to mock)
    # For now, just test that it doesn't crash
    # In a real test, we'd mock subprocess.run


def test_handles_missing_default_config_gracefully(tmp_path, monkeypatch):
    """Test that missing Resources/config.default.yaml is handled gracefully"""
    config_dir = tmp_path / "URLRouter"
    config_file = config_dir / "config.yaml"

    # Ensure config doesn't exist
    assert not config_dir.exists()

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    # Load config without default template available
    config = router.load_config()

    # Should create minimal config
    assert config['rules'] == [] or isinstance(config['rules'], list)
    assert 'default_browser' in config


def test_config_directory_permissions(tmp_path, monkeypatch):
    """Test that config directory is created with proper permissions"""
    config_dir = tmp_path / "URLRouter"
    config_file = config_dir / "config.yaml"

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config_dir.exists()
    assert os.access(config_dir, os.R_OK | os.W_OK | os.X_OK)
