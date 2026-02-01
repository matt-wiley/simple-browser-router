#!/bin/bash
# Test runner for URLRouter

echo "Running URLRouter test suite..."
echo

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run pytest with coverage
python -m pytest tests/ -v --cov=router --cov-report=term-missing

exit_code=$?

if [ $exit_code -eq 0 ]; then
    echo
    echo "✓ All tests passed!"
else
    echo
    echo "✗ Some tests failed"
fi

exit $exit_code
