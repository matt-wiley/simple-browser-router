"""
Test domain pattern matching functionality
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from router import match_domain


def test_exact_match():
    """Test exact domain matching"""
    rules = [
        {
            'domains': ['github.com'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('https://github.com/repo', rules) == 'Chrome'


def test_wildcard_subdomain():
    """Test wildcard subdomain matching (*.dev)"""
    rules = [
        {
            'domains': ['*.dev'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('https://api.dev/endpoint', rules) == 'Chrome'
    assert match_domain('https://sub.example.dev/path', rules) == 'Chrome'


def test_wildcard_tld():
    """Test wildcard TLD matching (example.*)"""
    rules = [
        {
            'domains': ['example.*'],
            'browser': 'Firefox'
        }
    ]
    assert match_domain('https://example.com', rules) == 'Firefox'
    assert match_domain('https://example.org', rules) == 'Firefox'
    assert match_domain('https://example.dev', rules) == 'Firefox'


def test_port_wildcard():
    """Test port wildcard matching (localhost:*)"""
    rules = [
        {
            'domains': ['localhost:*'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('http://localhost:3000', rules) == 'Chrome'
    assert match_domain('http://localhost:8080', rules) == 'Chrome'
    assert match_domain('http://localhost:5000/api', rules) == 'Chrome'


def test_port_specific():
    """Test specific port matching (localhost:3000)"""
    rules = [
        {
            'domains': ['localhost:3000'],
            'browser': 'Chrome'
        },
        {
            'domains': ['localhost:8080'],
            'browser': 'Firefox'
        }
    ]
    assert match_domain('http://localhost:3000', rules) == 'Chrome'
    assert match_domain('http://localhost:8080', rules) == 'Firefox'


def test_no_match_returns_none():
    """Test that non-matching URLs return None"""
    rules = [
        {
            'domains': ['github.com'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('https://example.com', rules) == None


def test_multiple_domains_per_rule():
    """Test multiple domains in a single rule"""
    rules = [
        {
            'domains': ['github.com', 'gitlab.com', '*.github.com'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('https://github.com', rules) == 'Chrome'
    assert match_domain('https://gitlab.com', rules) == 'Chrome'
    assert match_domain('https://gist.github.com', rules) == 'Chrome'


def test_first_matching_rule_wins():
    """Test that the first matching rule is used"""
    rules = [
        {
            'domains': ['*.com'],
            'browser': 'Chrome'
        },
        {
            'domains': ['github.com'],
            'browser': 'Firefox'
        }
    ]
    assert match_domain('https://github.com', rules) == 'Chrome'


def test_subdomain_matching():
    """Test various subdomain patterns"""
    rules = [
        {
            'domains': ['*.example.com'],
            'browser': 'Safari'
        }
    ]
    assert match_domain('https://api.example.com', rules) == 'Safari'
    assert match_domain('https://www.example.com', rules) == 'Safari'
    assert match_domain('https://deep.sub.example.com', rules) == 'Safari'  # fnmatch does match multiple levels


def test_empty_rules():
    """Test with empty rules list"""
    assert match_domain('https://example.com', []) == None


def test_rule_without_browser():
    """Test rule without browser key is skipped"""
    rules = [
        {
            'domains': ['github.com']
            # Missing 'browser' key
        },
        {
            'domains': ['github.com'],
            'browser': 'Chrome'
        }
    ]
    assert match_domain('https://github.com', rules) == 'Chrome'


def test_malformed_url_handling():
    """Test that malformed URLs are handled gracefully"""
    rules = [
        {
            'domains': ['github.com'],
            'browser': 'Chrome'
        }
    ]
    # These should return None rather than crash
    assert match_domain('not-a-url', rules) is None
    assert match_domain('', rules) is None
