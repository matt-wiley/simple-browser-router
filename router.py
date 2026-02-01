#!/usr/bin/env python3
"""
URLRouter - Routes URLs to specific browsers based on domain matching rules.
"""

import sys
import subprocess
from pathlib import Path

# Add bundled libraries to path (for PyYAML)
# Check if we're running from inside an app bundle
script_path = Path(__file__).resolve()
if 'URLRouter.app/Contents/MacOS' in str(script_path):
    # We're inside the app bundle - go up to Contents/ then to Resources/
    contents_dir = script_path.parent.parent
    lib_path = contents_dir / "Resources" / "lib" / "python"
    if lib_path.exists():
        sys.path.insert(0, str(lib_path))

import yaml
from urllib.parse import urlparse
import fnmatch
import os


CONFIG_DIR = Path.home() / "Library" / "Application Support" / "URLRouter"
CONFIG_FILE = CONFIG_DIR / "config.yaml"


def load_config():
    """Load configuration from user config file, creating from default if needed."""
    # Get default config path (from app bundle or local)
    if getattr(sys, 'frozen', False):
        # Running from app bundle
        bundle_dir = Path(sys.executable).parent.parent
        default_config = bundle_dir / "Resources" / "config.default.yaml"
    else:
        # Running as script
        default_config = Path(__file__).parent / "config.default.yaml"

    # Create config directory if it doesn't exist
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    # If user config doesn't exist, copy from default
    if not CONFIG_FILE.exists():
        if default_config.exists():
            import shutil
            shutil.copy(default_config, CONFIG_FILE)
            print(f"Created default config at {CONFIG_FILE}", file=sys.stderr)
        else:
            # Fallback: create minimal config
            default = {
                'rules': [],
                'default_browser': 'Safari'
            }
            with open(CONFIG_FILE, 'w') as f:
                yaml.dump(default, f)
            print(f"Created minimal config at {CONFIG_FILE}", file=sys.stderr)

    # Load config
    try:
        with open(CONFIG_FILE, 'r') as f:
            config = yaml.safe_load(f)
            if config is None:
                config = {}
            # Ensure required keys exist
            if 'rules' not in config:
                config['rules'] = []
            if 'default_browser' not in config:
                config['default_browser'] = 'Safari'
            return config
    except Exception as e:
        print(f"Error loading config: {e}. Using defaults.", file=sys.stderr)
        return {
            'rules': [],
            'default_browser': 'Safari'
        }


def match_domain(url, rules):
    """
    Match URL against domain patterns and return the browser name.
    Returns None if no match found.

    Supports wildcards:
    - *.example.com matches any subdomain
    - example.* matches any TLD
    - localhost:* matches any port
    - localhost:3000 matches specific port
    """
    try:
        parsed = urlparse(url)
        netloc = parsed.netloc

        # Strip username:password@ if present
        if '@' in netloc:
            netloc = netloc.split('@', 1)[1]

        # Try each rule
        for rule in rules:
            domains = rule.get('domains', [])
            browser = rule.get('browser')

            if not browser:
                continue

            for pattern in domains:
                # Check for exact match first
                if netloc == pattern:
                    return browser

                # Check for wildcard match
                if fnmatch.fnmatch(netloc, pattern):
                    return browser

                # Special handling for port wildcards (localhost:*)
                if ':*' in pattern:
                    base_pattern = pattern.replace(':*', '')
                    if netloc.startswith(base_pattern + ':'):
                        return browser

        return None
    except Exception as e:
        print(f"Error matching domain: {e}", file=sys.stderr)
        return None


def find_browser(browser_name):
    """
    Find browser application by name.
    Searches in:
    - /Applications/
    - /Applications/Utilities/
    - ~/Applications/

    Returns full path to .app bundle or None if not found.
    """
    # Ensure it has .app extension
    if not browser_name.endswith('.app'):
        browser_name = f"{browser_name}.app"

    # Search paths
    search_paths = [
        Path('/Applications'),
        Path('/Applications/Utilities'),
        Path.home() / 'Applications'
    ]

    for search_path in search_paths:
        browser_path = search_path / browser_name
        if browser_path.exists():
            return str(browser_path)

    return None


def launch_browser(browser_path, url):
    """Launch browser with the given URL using the 'open' command."""
    try:
        subprocess.run(
            ['open', '-a', browser_path, url],
            check=True,
            capture_output=True,
            timeout=10
        )
        print(f"Launched {browser_path} with {url}", file=sys.stderr)
    except subprocess.TimeoutExpired:
        print(f"Timeout launching {browser_path}", file=sys.stderr)
        raise
    except subprocess.CalledProcessError as e:
        print(f"Error launching {browser_path}: {e.stderr.decode()}", file=sys.stderr)
        raise
    except Exception as e:
        print(f"Unexpected error launching browser: {e}", file=sys.stderr)
        raise


def main():
    """Main entry point: load config, match domain, launch browser."""
    if len(sys.argv) < 2:
        print("Usage: router.py <URL>", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    # Validate URL
    if not url or not url.strip():
        print("Error: Empty URL", file=sys.stderr)
        sys.exit(1)

    # Basic URL validation
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            print(f"Error: Invalid URL format: {url}", file=sys.stderr)
            sys.exit(1)
    except Exception as e:
        print(f"Error: Malformed URL: {e}", file=sys.stderr)
        sys.exit(1)

    # Load config
    config = load_config()

    # Find matching rule
    matched_browser = match_domain(url, config.get('rules', []))

    # Use matched browser or fall back to default
    browser_name = matched_browser or config.get('default_browser', 'Safari')

    # Find browser
    browser_path = find_browser(browser_name)

    if not browser_path:
        # Try default browser as fallback
        default_browser = config.get('default_browser', 'Safari')
        if browser_name != default_browser:
            print(f"Browser {browser_name} not found, trying {default_browser}", file=sys.stderr)
            browser_path = find_browser(default_browser)

        if not browser_path:
            print(f"Error: Browser {browser_name} not found", file=sys.stderr)
            # Last resort: try to open with system default
            try:
                subprocess.run(['open', url], check=True, timeout=10)
                sys.exit(0)
            except:
                sys.exit(1)

    # Launch browser
    try:
        launch_browser(browser_path, url)
        sys.exit(0)
    except Exception:
        sys.exit(1)


if __name__ == '__main__':
    main()
