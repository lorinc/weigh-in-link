"""
Pytest configuration for Sprint 2 UAT tests.
"""
import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Configure browser context for all tests."""
    return {
        **browser_context_args,
        "viewport": {
            "width": 1280,
            "height": 720,
        },
        "record_video_dir": "test-results/videos",
        "record_video_size": {"width": 1280, "height": 720},
    }


@pytest.fixture(scope="function", autouse=True)
def setup_test_isolation(page):
    """Ensure each test starts with a clean state."""
    page.context.clear_cookies()
    page.context.clear_permissions()
