"""
Test URL parsing and validation
"""

import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).parent.parent))

from router import match_domain


def test_valid_http_url():
    """Test valid HTTP URLs"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    assert match_domain('http://example.com', rules) == 'Safari'
    assert match_domain('http://example.com/', rules) == 'Safari'
    assert match_domain('http://example.com/path', rules) == 'Safari'


def test_valid_https_url():
    """Test valid HTTPS URLs"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    assert match_domain('https://example.com', rules) == 'Safari'
    assert match_domain('https://example.com/', rules) == 'Safari'
    assert match_domain('https://example.com/path', rules) == 'Safari'


def test_url_with_query_parameters():
    """Test URLs with query parameters"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    assert match_domain('https://example.com?key=value', rules) == 'Safari'
    assert match_domain('https://example.com?key=value&other=123', rules) == 'Safari'
    assert match_domain('https://example.com/path?query=test', rules) == 'Safari'


def test_url_with_fragment():
    """Test URLs with fragments (#anchor)"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    assert match_domain('https://example.com#anchor', rules) == 'Safari'
    assert match_domain('https://example.com/path#section', rules) == 'Safari'
    assert match_domain('https://example.com?q=test#results', rules) == 'Safari'


def test_url_with_unicode():
    """Test URLs with unicode characters"""
    rules = [{'domains': ['例え.jp'], 'browser': 'Safari'}]
    # Unicode domain
    result = match_domain('https://例え.jp', rules)
    # May or may not match depending on encoding


def test_url_with_port():
    """Test URLs with explicit ports"""
    rules = [{'domains': ['example.com:8080'], 'browser': 'Safari'}]
    assert match_domain('https://example.com:8080', rules) == 'Safari'
    assert match_domain('https://example.com:8080/path', rules) == 'Safari'


def test_very_long_url():
    """Test very long URLs (2000+ characters)"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    long_path = 'a' * 2000
    long_url = f'https://example.com/{long_path}'
    assert match_domain(long_url, rules) == 'Safari'


def test_url_with_special_characters():
    """Test URLs with special characters"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    # URL-encoded space
    assert match_domain('https://example.com/path%20with%20spaces', rules) == 'Safari'
    # Other special chars
    assert match_domain('https://example.com/path-with-dash', rules) == 'Safari'
    assert match_domain('https://example.com/path_with_underscore', rules) == 'Safari'


def test_malformed_url_missing_protocol():
    """Test malformed URLs missing protocol"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    # Missing protocol - should not crash but may not match
    result = match_domain('example.com', rules)
    # Function should handle gracefully


def test_malformed_url_invalid_format():
    """Test malformed URLs with invalid format"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    # Various malformed URLs
    result1 = match_domain('not a url at all', rules)
    result2 = match_domain('ht!tp://bad.com', rules)
    result3 = match_domain('://missing-scheme.com', rules)
    # Should not crash


def test_empty_url():
    """Test empty URL string"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    result = match_domain('', rules)
    # Should handle gracefully


def test_url_with_username_password():
    """Test URLs with authentication"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]
    # URLs with credentials
    assert match_domain('https://user:pass@example.com', rules) == 'Safari'
    assert match_domain('https://user@example.com', rules) == 'Safari'


def test_url_parsing_edge_cases():
    """Test various URL parsing edge cases"""
    rules = [{'domains': ['example.com'], 'browser': 'Safari'}]

    # FTP URL (not http/https)
    result1 = match_domain('ftp://example.com', rules)

    # File URL
    result2 = match_domain('file:///path/to/file', rules)

    # Data URL
    result3 = match_domain('data:text/plain,hello', rules)

    # Should handle all without crashing


def test_localhost_variations():
    """Test various localhost formats"""
    rules = [{'domains': ['localhost'], 'browser': 'Safari'}]
    assert match_domain('http://localhost', rules) == 'Safari'

    rules2 = [{'domains': ['127.0.0.1'], 'browser': 'Chrome'}]
    assert match_domain('http://127.0.0.1', rules2) == 'Chrome'


def test_ipv6_urls():
    """Test IPv6 URLs"""
    rules = [{'domains': ['[::1]'], 'browser': 'Safari'}]
    # IPv6 localhost
    result = match_domain('http://[::1]/', rules)
    # May or may not match - just shouldn't crash
