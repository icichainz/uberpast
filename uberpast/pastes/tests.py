"""
Tests for paste functionality in UberPast.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Paste

User = get_user_model()


class PasteModelTest(TestCase):
    """Test the Paste model functionality."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
    
    def test_paste_creation(self):
        """Test creating a new paste."""
        paste = Paste.objects.create(
            title='Test Paste',
            content='print("Hello World")',
            language='python',
            author=self.user
        )
        
        self.assertEqual(paste.title, 'Test Paste')
        self.assertEqual(paste.content, 'print("Hello World")')
        self.assertEqual(paste.language, 'python')
        self.assertEqual(paste.author, self.user)
        self.assertTrue(paste.slug)  # Should have auto-generated slug
        self.assertEqual(paste.char_count, len(paste.content))
        self.assertEqual(paste.line_count, 1)
    
    def test_paste_permissions(self):
        """Test paste permission methods."""
        # Public paste
        public_paste = Paste.objects.create(
            content='public content',
            visibility=Paste.PUBLIC,
            author=self.user
        )
        
        # Private paste
        private_paste = Paste.objects.create(
            content='private content',
            visibility=Paste.PRIVATE,
            author=self.user
        )
        
        # Test viewing permissions
        self.assertTrue(public_paste.can_be_viewed_by(None))  # Anonymous user
        self.assertTrue(public_paste.can_be_viewed_by(self.user))  # Author
        
        self.assertFalse(private_paste.can_be_viewed_by(None))  # Anonymous user
        self.assertTrue(private_paste.can_be_viewed_by(self.user))  # Author
        
        # Test editing permissions
        self.assertTrue(public_paste.can_be_edited_by(self.user))  # Author
        self.assertFalse(public_paste.can_be_edited_by(None))  # Anonymous user


class PasteViewTest(TestCase):
    """Test paste views."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        self.paste = Paste.objects.create(
            title='Test Paste',
            content='print("Hello World")',
            language='python',
            visibility=Paste.PUBLIC,
            author=self.user
        )
    
    def test_paste_list_view(self):
        """Test the paste list view."""
        response = self.client.get(reverse('pastes:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Paste')
    
    def test_paste_detail_view(self):
        """Test the paste detail view."""
        response = self.client.get(reverse('pastes:detail', kwargs={'slug': self.paste.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Paste')
        self.assertContains(response, 'Hello World')
    
    def test_paste_create_view_authenticated(self):
        """Test paste creation when authenticated."""
        self.client.login(email='test@example.com', password='testpass123')
        
        response = self.client.get(reverse('pastes:create'))
        self.assertEqual(response.status_code, 200)
        
        # Test creating a paste
        data = {
            'title': 'New Test Paste',
            'content': 'console.log("Hello");',
            'language': 'javascript',
            'visibility': Paste.PUBLIC,
            'expiration_choice': Paste.NEVER,
        }
        response = self.client.post(reverse('pastes:create'), data)
        self.assertEqual(response.status_code, 302)  # Should redirect after creation
        
        # Check if paste was created
        paste = Paste.objects.get(title='New Test Paste')
        self.assertEqual(paste.content, 'console.log("Hello");')
        self.assertEqual(paste.author, self.user)
    
    def test_paste_create_view_anonymous(self):
        """Test paste creation when not authenticated (anonymous)."""
        response = self.client.get(reverse('pastes:create'))
        self.assertEqual(response.status_code, 200)
        
        # Test creating an anonymous paste
        data = {
            'title': 'Anonymous Paste',
            'content': 'def hello(): pass',
            'language': 'python',
            'visibility': Paste.PUBLIC,
            'expiration_choice': Paste.NEVER,
            'author_name': 'Anonymous User',
        }
        response = self.client.post(reverse('pastes:create'), data)
        self.assertEqual(response.status_code, 302)
        
        # Check if paste was created
        paste = Paste.objects.get(title='Anonymous Paste')
        self.assertEqual(paste.content, 'def hello(): pass')
        self.assertIsNone(paste.author)
        self.assertEqual(paste.author_name, 'Anonymous User')
    
    def test_paste_edit_permission(self):
        """Test that only the author can edit their paste."""
        # Try to edit without authentication
        response = self.client.get(reverse('pastes:edit', kwargs={'slug': self.paste.slug}))
        self.assertEqual(response.status_code, 302)  # Should redirect to login
        
        # Login as author and try to edit
        self.client.login(email='test@example.com', password='testpass123')
        response = self.client.get(reverse('pastes:edit', kwargs={'slug': self.paste.slug}))
        self.assertEqual(response.status_code, 200)
    
    def test_paste_raw_view(self):
        """Test the raw paste view."""
        response = self.client.get(reverse('pastes:raw', kwargs={'slug': self.paste.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode(), 'print("Hello World")')
        self.assertEqual(response['Content-Type'], 'text/plain; charset=utf-8')


class PasteSearchTest(TestCase):
    """Test paste search functionality."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        
        # Create test pastes
        Paste.objects.create(
            title='Python Script',
            content='print("Hello Python")',
            language='python',
            visibility=Paste.PUBLIC,
            author=self.user
        )
        
        Paste.objects.create(
            title='JavaScript Code',
            content='console.log("Hello JS")',
            language='javascript',
            visibility=Paste.PUBLIC,
            author=self.user
        )
    
    def test_search_by_title(self):
        """Test searching pastes by title."""
        response = self.client.get(reverse('pastes:list') + '?q=Python')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python Script')
        self.assertNotContains(response, 'JavaScript Code')
    
    def test_search_by_content(self):
        """Test searching pastes by content."""
        response = self.client.get(reverse('pastes:list') + '?q=console.log')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'JavaScript Code')
        self.assertNotContains(response, 'Python Script')
    
    def test_search_by_language(self):
        """Test searching pastes by language."""
        response = self.client.get(reverse('pastes:list') + '?q=python')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python Script')