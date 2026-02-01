"""
Test configuration loading and validation
"""

import sys
from pathlib import Path
import tempfile
import os
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent))

import router


def test_load_valid_config(tmp_path, monkeypatch):
    """Test loading a valid YAML config"""
    # Create temporary config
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

    # Monkey patch the config paths
    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['default_browser'] == 'Safari'
    assert len(config['rules']) == 1
    assert config['rules'][0]['browser'] == 'Chrome'


def test_missing_config_creates_from_default(tmp_path, monkeypatch):
    """Test that missing config file is created from default"""
    config_dir = tmp_path / "URLRouter"
    config_file = config_dir / "config.yaml"

    # Config doesn't exist yet
    assert not config_file.exists()

    # Monkey patch paths
    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    # Should have created the config
    assert config_file.exists()
    assert 'rules' in config
    assert 'default_browser' in config


def test_invalid_yaml_uses_defaults(tmp_path, monkeypatch, capsys):
    """Test that invalid YAML syntax falls back to defaults"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    # Write invalid YAML
    with open(config_file, 'w') as f:
        f.write("{ invalid yaml: [unclosed")

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    # Should return defaults
    assert config['rules'] == []
    assert config['default_browser'] == 'Safari'

    # Should log error
    captured = capsys.readouterr()
    assert "Error loading config" in captured.err


def test_empty_rules_array(tmp_path, monkeypatch):
    """Test config with empty rules array"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [],
        'default_browser': 'Chrome'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['rules'] == []
    assert config['default_browser'] == 'Chrome'


def test_missing_default_browser_key(tmp_path, monkeypatch):
    """Test config missing default_browser uses system default"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'rules': [
            {
                'domains': ['github.com'],
                'browser': 'Chrome'
            }
        ]
        # Missing 'default_browser'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['default_browser'] == 'Safari'
    assert len(config['rules']) == 1


def test_missing_rules_key(tmp_path, monkeypatch):
    """Test config missing rules key gets empty array"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_data = {
        'default_browser': 'Firefox'
        # Missing 'rules'
    }

    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['rules'] == []
    assert config['default_browser'] == 'Firefox'


def test_null_config_file(tmp_path, monkeypatch):
    """Test completely empty/null config file"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    # Write empty file
    with open(config_file, 'w') as f:
        f.write('')

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['rules'] == []
    assert config['default_browser'] == 'Safari'


def test_config_with_comments(tmp_path, monkeypatch):
    """Test that YAML comments are handled correctly"""
    config_dir = tmp_path / "URLRouter"
    config_dir.mkdir()
    config_file = config_dir / "config.yaml"

    config_text = """
# This is a comment
rules:
  # Development domains
  - domains:
      - github.com  # Inline comment
    browser: Chrome

default_browser: Safari  # Default
"""

    with open(config_file, 'w') as f:
        f.write(config_text)

    monkeypatch.setattr(router, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(router, 'CONFIG_FILE', config_file)

    config = router.load_config()

    assert config['default_browser'] == 'Safari'
    assert len(config['rules']) == 1
