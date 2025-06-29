"""
Tests for UberPast landing page functionality.
"""

from django.test import TestCase, Client
from django.urls import reverse


class LandingPageTests(TestCase):
    """Test cases for landing page views and functionality."""
    
    def setUp(self):
        """Set up test client."""
        self.client = Client()
    
    def test_home_page_loads(self):
        """Test that home page loads successfully."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'UberPast')
        self.assertContains(response, 'Collaborative Pastebin')
        
    def test_home_page_contains_features(self):
        """Test that home page displays feature information."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Real-time Collaboration')
        self.assertContains(response, 'Syntax Highlighting')
        self.assertContains(response, 'Team Workspaces')
        self.assertContains(response, 'Secure Sharing')
        
    def test_home_page_contains_pricing(self):
        """Test that home page displays pricing information."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Free')
        self.assertContains(response, 'Pro')
        self.assertContains(response, 'Team')
        self.assertContains(response, '$9')
        self.assertContains(response, '$29')
        
    def test_about_page_loads(self):
        """Test that about page loads successfully."""
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'About UberPast')
        self.assertContains(response, 'Our Mission')
        
    def test_features_page_loads(self):
        """Test that features page loads successfully."""
        response = self.client.get(reverse('features'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Powerful Features')
        self.assertContains(response, 'Real-time Collaboration')
        self.assertContains(response, 'Syntax Highlighting')
        
    def test_pricing_page_loads(self):
        """Test that pricing page loads successfully."""
        response = self.client.get(reverse('pricing'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Simple, Transparent Pricing')
        self.assertContains(response, 'Feature Comparison')
        
    def test_pricing_page_contains_plans(self):
        """Test that pricing page displays all pricing plans."""
        response = self.client.get(reverse('pricing'))
        self.assertContains(response, 'Free')
        self.assertContains(response, 'Pro')
        self.assertContains(response, 'Team')
        self.assertContains(response, '14-day free trial')
        
    def test_navigation_links(self):
        """Test that navigation links work correctly."""
        # Test home page navigation
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'href="/features/"')
        self.assertContains(response, 'href="/pricing/"')
        self.assertContains(response, 'href="/about/"')
        
    def test_responsive_design_meta_tags(self):
        """Test that responsive design meta tags are present."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'viewport')
        self.assertContains(response, 'width=device-width')
        
    def test_tailwindcss_loaded(self):
        """Test that TailwindCSS is loaded."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'tailwindcss.com')
        
    def test_htmx_loaded(self):
        """Test that HTMX is loaded."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'htmx.org')
        
    def test_alpinejs_loaded(self):
        """Test that Alpine.js is loaded."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'alpinejs')
        
    def test_page_titles(self):
        """Test that page titles are correct."""
        # Home page
        response = self.client.get(reverse('home'))
        self.assertContains(response, '<title>UberPast - Collaborative Pastebin for Developers</title>')
        
        # About page
        response = self.client.get(reverse('about'))
        self.assertContains(response, '<title>About UberPast - Collaborative Pastebin</title>')
        
        # Features page
        response = self.client.get(reverse('features'))
        self.assertContains(response, '<title>Features - UberPast Collaborative Pastebin</title>')
        
        # Pricing page
        response = self.client.get(reverse('pricing'))
        self.assertContains(response, '<title>Pricing - UberPast Collaborative Pastebin</title>')
        
    def test_meta_descriptions(self):
        """Test that meta descriptions are present."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'name="description"')
        self.assertContains(response, 'Secure, real-time collaborative pastebin')
        
    def test_home_view_context(self):
        """Test that HomeView provides correct context data."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        
        # Check that features are in context
        self.assertIn('features', response.context)
        self.assertIn('pricing_tiers', response.context)
        
        # Verify specific features
        features = response.context['features']
        feature_titles = [f['title'] for f in features]
        self.assertIn('Real-time Collaboration', feature_titles)
        self.assertIn('Syntax Highlighting', feature_titles)
        self.assertIn('Team Workspaces', feature_titles)
        
        # Verify pricing tiers
        pricing_tiers = response.context['pricing_tiers']
        tier_names = [t['name'] for t in pricing_tiers]
        self.assertIn('Free', tier_names)
        self.assertIn('Pro', tier_names)
        self.assertIn('Team', tier_names)
        
    def test_pricing_view_context(self):
        """Test that pricing view provides correct context data."""
        response = self.client.get(reverse('pricing'))
        self.assertEqual(response.status_code, 200)
        
        # Check that pricing_tiers are in context
        self.assertIn('pricing_tiers', response.context)
        
        pricing_tiers = response.context['pricing_tiers']
        self.assertEqual(len(pricing_tiers), 3)
        
        # Check Pro plan details
        pro_plan = next(t for t in pricing_tiers if t['name'] == 'Pro')
        self.assertEqual(pro_plan['price'], '$9')
        self.assertTrue(pro_plan['popular'])
        
    def test_footer_links(self):
        """Test that footer contains correct links."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, '&copy; 2024 UberPast')
        self.assertContains(response, 'All rights reserved')
        
    def test_cta_buttons_present(self):
        """Test that call-to-action buttons are present."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Start Free Trial')
        self.assertContains(response, 'Get Started')
        
    def test_social_proof_section(self):
        """Test that social proof section is present."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Trusted by developers')
        
    def test_demo_section(self):
        """Test that demo section is present on home page."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'See UberPast in Action')
        self.assertContains(response, 'demo.uberpast.com')
        
    def test_faq_section_on_pricing(self):
        """Test that FAQ section is present on pricing page."""
        response = self.client.get(reverse('pricing'))
        self.assertContains(response, 'Frequently Asked Questions')
        self.assertContains(response, 'How does the free trial work?')
        self.assertContains(response, 'Can I upgrade or downgrade')