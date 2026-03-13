"""
E2E tests for Sprint 2: Sprint Creation Flow
Tests the complete user journey from form to confirmation.
"""
import os
import re
import pytest
from playwright.sync_api import Page, expect


BASE_URL = os.getenv("STAGING_URL", "http://localhost:8000")


class TestSprintCreation:
    """Test sprint creation end-to-end flow."""
    
    def test_loads_sprint_creation_form(self, page: Page):
        """Test that the sprint creation form loads correctly."""
        page.goto(BASE_URL)
        
        expect(page.locator("h2")).to_contain_text("Create a Weigh-In Sprint")
        
        expect(page.locator("#title")).to_be_visible()
        expect(page.locator("#welcome_message")).to_be_visible()
        expect(page.locator("#starts_at")).to_be_visible()
        expect(page.locator("#ends_at")).to_be_visible()
        expect(page.locator("#support_budget")).to_be_visible()
        expect(page.locator("#email_verification_required")).to_be_visible()
    
    def test_validates_required_fields(self, page: Page):
        """Test that required field validation works."""
        page.goto(BASE_URL)
        
        submit_btn = page.locator("#submitBtn")
        submit_btn.click()
        
        title_input = page.locator("#title")
        expect(title_input).to_have_attribute("required", "")
    
    def test_character_counter_updates(self, page: Page):
        """Test that character counters update in real-time."""
        page.goto(BASE_URL)
        
        title_input = page.locator("#title")
        title_counter = page.locator("#titleCounter")
        
        title_input.fill("Test Sprint")
        expect(title_counter).to_contain_text("11/100")
        
        welcome_input = page.locator("#welcome_message")
        welcome_counter = page.locator("#welcomeCounter")
        
        welcome_input.fill("This is a test sprint for feedback collection.")
        expect(welcome_counter).to_contain_text("50/500")
    
    def test_validates_date_constraints(self, page: Page):
        """Test that date validation works (end after start)."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Test Sprint")
        page.locator("#welcome_message").fill("Test welcome message for the sprint.")
        
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-11-30T10:00")
        
        page.locator("#submitBtn").click()
        
        error = page.locator("#dateError")
        expect(error).to_be_visible()
        expect(error).to_contain_text("End date must be after start date")
    
    def test_accepts_valid_sprint_data(self, page: Page):
        """Test successful sprint creation with valid data."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Q1 Product Feedback")
        page.locator("#welcome_message").fill("Share your thoughts on our Q1 product roadmap and priorities.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-15T18:00")
        page.locator("#support_budget").fill("7")
        page.locator("#email_verification_required").check()
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        expect(page.locator("h2")).to_contain_text("Sprint Created Successfully")
    
    def test_generates_admin_url(self, page: Page):
        """Test that admin URL is generated and displayed."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Admin URL Test Sprint")
        page.locator("#welcome_message").fill("Testing admin URL generation functionality.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        admin_url_input = page.locator("#adminUrl")
        expect(admin_url_input).to_be_visible()
        
        admin_url = admin_url_input.input_value()
        assert "/admin/" in admin_url
        assert len(admin_url) > 50
    
    def test_displays_shareable_url(self, page: Page):
        """Test that shareable public URL is displayed."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Public URL Test Sprint")
        page.locator("#welcome_message").fill("Testing public URL generation.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        public_url_input = page.locator("#publicUrl")
        expect(public_url_input).to_be_visible()
        
        public_url = public_url_input.input_value()
        assert "/sprint/" in public_url
        assert "/admin/" not in public_url
    
    def test_copies_urls_to_clipboard(self, page: Page):
        """Test clipboard copy functionality."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Clipboard Test Sprint")
        page.locator("#welcome_message").fill("Testing clipboard copy functionality.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        public_copy_btn = page.locator("#publicCopyBtn")
        public_copy_btn.click()
        
        expect(public_copy_btn).to_contain_text("Copied!")
        
        toast = page.locator("#copyToast")
        expect(toast).to_be_visible()
    
    def test_displays_sprint_details(self, page: Page):
        """Test that sprint details are displayed on confirmation."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Details Test Sprint")
        page.locator("#welcome_message").fill("Testing sprint details display.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        expect(page.get_by_text("Sprint ID")).to_be_visible()
        expect(page.get_by_text("Status")).to_be_visible()
        expect(page.get_by_text("Scheduled")).to_be_visible()
    
    def test_admin_dashboard_link_works(self, page: Page):
        """Test that admin dashboard link navigates correctly."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Dashboard Link Test")
        page.locator("#welcome_message").fill("Testing admin dashboard navigation.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        admin_link = page.get_by_role("link", name="Go to Admin Dashboard")
        expect(admin_link).to_be_visible()
        
        admin_link.click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/admin/.+"), timeout=5000)
        expect(page.locator("h1")).to_contain_text("Dashboard Link Test")
    
    def test_create_another_sprint_link(self, page: Page):
        """Test that create another sprint link works."""
        page.goto(BASE_URL)
        
        page.locator("#title").fill("Another Sprint Test")
        page.locator("#welcome_message").fill("Testing create another sprint link.")
        page.locator("#starts_at").fill("2026-12-01T10:00")
        page.locator("#ends_at").fill("2026-12-10T18:00")
        
        page.locator("#submitBtn").click()
        
        page.wait_for_url(re.compile(r"/sprint/.+/confirmation"), timeout=5000)
        
        create_another_link = page.get_by_role("link", name="Create Another Sprint")
        expect(create_another_link).to_be_visible()
        
        create_another_link.click()
        
        page.wait_for_url(BASE_URL, timeout=5000)
        expect(page.locator("h2")).to_contain_text("Create a Weigh-In Sprint")
