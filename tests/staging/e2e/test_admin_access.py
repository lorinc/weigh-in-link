"""
E2E tests for Sprint 2: Admin Access and Authentication
Tests admin URL access, token validation, and dashboard functionality.
"""
import os
import re
import pytest
from playwright.sync_api import Page, expect


BASE_URL = os.getenv("STAGING_URL", "http://localhost:8000")


class TestAdminAccess:
    """Test admin authentication and access control."""
    
    @pytest.fixture
    def created_sprint(self, page: Page):
        """Fixture to create a sprint and return URLs."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Admin Access Test Sprint")
        page.locator("#welcome_message").fill("Testing admin access and authentication.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-15T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        admin_url = page.locator("#adminUrl").input_value()
        public_url = page.locator("#publicUrl").input_value()
        
        sprint_id_match = re.search(r"/sprint/([^/]+)/", admin_url)
        sprint_id = sprint_id_match.group(1) if sprint_id_match else None
        
        return {
            "admin_url": admin_url,
            "public_url": public_url,
            "sprint_id": sprint_id
        }
    
    def test_admin_url_authenticates_correctly(self, page: Page, created_sprint):
        """Test that valid admin URL grants access to dashboard."""
        page.goto(created_sprint["admin_url"])
        
        expect(page.locator("h1")).to_contain_text("Admin Access Test Sprint")
        expect(page.get_by_text("Admin Dashboard")).to_be_visible()
    
    def test_invalid_admin_token_returns_403(self, page: Page, created_sprint):
        """Test that invalid admin token is rejected."""
        invalid_url = created_sprint["admin_url"].replace(
            created_sprint["admin_url"].split("/")[-1],
            "invalid_token_12345"
        )
        
        page.goto(invalid_url)
        
        expect(page.locator("body")).to_contain_text("403")
    
    def test_admin_sees_sprint_dashboard(self, page: Page, created_sprint):
        """Test that admin dashboard displays correctly."""
        page.goto(created_sprint["admin_url"])
        
        expect(page.get_by_text("Participants")).to_be_visible()
        expect(page.get_by_text("Topics")).to_be_visible()
        expect(page.get_by_text("Total Supports")).to_be_visible()
        expect(page.get_by_text("Time Remaining")).to_be_visible()
    
    def test_admin_sees_sprint_configuration(self, page: Page, created_sprint):
        """Test that sprint configuration is displayed."""
        page.goto(created_sprint["admin_url"])
        
        expect(page.get_by_text("Sprint Configuration")).to_be_visible()
        expect(page.get_by_text("Sprint ID")).to_be_visible()
        expect(page.get_by_text("Support Budget")).to_be_visible()
        expect(page.get_by_text("Start Date")).to_be_visible()
        expect(page.get_by_text("End Date")).to_be_visible()
    
    def test_admin_can_access_edit_page(self, page: Page, created_sprint):
        """Test that admin can navigate to edit page."""
        page.goto(created_sprint["admin_url"])
        
        edit_btn = page.get_by_role("link", name="Edit Sprint")
        expect(edit_btn).to_be_visible()
        
        edit_btn.click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/admin/.+/edit"), timeout=5000)
        expect(page.locator("h2")).to_contain_text("Edit Sprint")
    
    def test_admin_can_view_public_page(self, page: Page, created_sprint):
        """Test that admin can view public page link."""
        page.goto(created_sprint["admin_url"])
        
        view_public_link = page.get_by_role("link", name="View Public Page")
        expect(view_public_link).to_be_visible()
    
    def test_admin_can_copy_public_link(self, page: Page, created_sprint):
        """Test that admin can copy public link from dashboard."""
        page.goto(created_sprint["admin_url"])
        
        copy_btn = page.get_by_role("button", name="Copy Public Link")
        expect(copy_btn).to_be_visible()
        
        copy_btn.click()
        
        toast = page.locator("#copyToast")
        expect(toast).to_be_visible()
    
    def test_dashboard_shows_scheduled_state(self, page: Page, created_sprint):
        """Test that dashboard shows correct state for scheduled sprint."""
        page.goto(created_sprint["admin_url"])
        
        expect(page.get_by_text("Scheduled")).to_be_visible()
