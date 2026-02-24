"""
Tests for user authentication system.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core import mail
from django.utils import timezone
from datetime import timedelta
import uuid

from .models import PasswordResetToken
from .forms import UserRegistrationForm, UserLoginForm, PasswordResetRequestForm

User = get_user_model()


class UserModelTests(TestCase):
    """Tests for the custom User model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )
    
    def test_user_creation(self):
        """Test user is created with correct attributes."""
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.username, 'test@example.com')
        self.assertFalse(self.user.email_verified)
        self.assertTrue(self.user.check_password('testpass123'))
    
    def test_user_str_method(self):
        """Test string representation of user."""
        self.assertEqual(str(self.user), 'test@example.com')
    
    def test_full_name_property(self):
        """Test full_name property."""
        self.assertEqual(self.user.full_name, 'John Doe')
        
        # Test with no names
        user_no_name = User.objects.create_user(
            email='noname@example.com',
            username='noname@example.com',
            password='testpass123'
        )
        self.assertEqual(user_no_name.full_name, 'noname@example.com')
    
    def test_display_name_property(self):
        """Test display_name property."""
        self.assertEqual(self.user.display_name, 'John')
        
        # Test with no first name
        user_no_name = User.objects.create_user(
            email='noname@example.com',
            username='noname@example.com',
            password='testpass123'
        )
        self.assertEqual(user_no_name.display_name, 'noname')
    
    def test_email_verification_token_generation(self):
        """Test email verification token generation."""
        token = self.user.generate_verification_token()
        
        self.assertIsNotNone(self.user.email_verification_token)
        self.assertIsNotNone(self.user.email_verification_sent_at)
        self.assertEqual(token, self.user.email_verification_token)
    
    def test_email_verification_token_validity(self):
        """Test email verification token validity."""
        # Fresh token should be valid
        self.user.generate_verification_token()
        self.assertTrue(self.user.is_verification_token_valid())
        
        # Expired token should be invalid
        self.user.email_verification_sent_at = timezone.now() - timedelta(hours=25)
        self.user.save()
        self.assertFalse(self.user.is_verification_token_valid())
        
        # No token should be invalid
        self.user.email_verification_sent_at = None
        self.user.save()
        self.assertFalse(self.user.is_verification_token_valid())
    
    def test_email_verification(self):
        """Test email verification process."""
        self.user.generate_verification_token()
        self.assertFalse(self.user.email_verified)
        
        self.user.verify_email()
        self.assertTrue(self.user.email_verified)
        self.assertIsNone(self.user.email_verification_token)
        self.assertIsNone(self.user.email_verification_sent_at)


class PasswordResetTokenTests(TestCase):
    """Tests for password reset token model."""
    
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
    
    def test_token_creation(self):
        """Test password reset token creation."""
        token = PasswordResetToken.create_for_user(self.user)
        
        self.assertEqual(token.user, self.user)
        self.assertIsNotNone(token.token)
        self.assertIsNone(token.used_at)
        self.assertTrue(token.is_valid)
    
    def test_token_invalidation(self):
        """Test token invalidation when creating new token."""
        # Create first token
        token1 = PasswordResetToken.create_for_user(self.user)
        self.assertTrue(token1.is_valid)
        
        # Create second token should invalidate first
        token2 = PasswordResetToken.create_for_user(self.user)
        token1.refresh_from_db()
        
        self.assertFalse(token1.is_valid)
        self.assertTrue(token2.is_valid)
    
    def test_token_expiry(self):
        """Test token expiry."""
        token = PasswordResetToken.create_for_user(self.user)
        
        # Fresh token should be valid
        self.assertTrue(token.is_valid)
        
        # Expired token should be invalid
        token.created_at = timezone.now() - timedelta(hours=2)
        token.save()
        self.assertFalse(token.is_valid)
    
    def test_token_usage(self):
        """Test token usage marking."""
        token = PasswordResetToken.create_for_user(self.user)
        self.assertTrue(token.is_valid)
        
        token.mark_as_used()
        self.assertFalse(token.is_valid)
        self.assertIsNotNone(token.used_at)


class AuthenticationFormsTests(TestCase):
    """Tests for authentication forms."""
    
    def test_user_registration_form_valid(self):
        """Test valid user registration form."""
        form_data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        }
        form = UserRegistrationForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_user_registration_form_duplicate_email(self):
        """Test registration form with duplicate email."""
        User.objects.create_user(
            email='existing@example.com',
            username='existing@example.com',
            password='testpass123'
        )
        
        form_data = {
            'email': 'existing@example.com',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        }
        form = UserRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    def test_user_registration_form_password_mismatch(self):
        """Test registration form with password mismatch."""
        form_data = {
            'email': 'newuser@example.com',
            'password1': 'complexpass123',
            'password2': 'differentpass123'
        }
        form = UserRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
    
    def test_user_login_form_valid(self):
        """Test valid login form."""
        user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        
        form_data = {
            'username': 'test@example.com',
            'password': 'testpass123'
        }
        form = UserLoginForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_password_reset_request_form_valid(self):
        """Test valid password reset request form."""
        User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123'
        )
        
        form_data = {'email': 'test@example.com'}
        form = PasswordResetRequestForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_password_reset_request_form_nonexistent_email(self):
        """Test password reset form with nonexistent email."""
        form_data = {'email': 'nonexistent@example.com'}
        form = PasswordResetRequestForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)


class AuthenticationViewsTests(TestCase):
    """Tests for authentication views."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@example.com',
            username='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
    
    def test_register_view_get(self):
        """Test registration view GET request."""
        response = self.client.get(reverse('auth:register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create your account')
        self.assertContains(response, 'UberPast')
    
    def test_register_view_post_valid(self):
        """Test registration view with valid POST data."""
        form_data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        }
        response = self.client.post(reverse('auth:register'), data=form_data)
        
        # Should redirect to login
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('auth:login'))
        
        # User should be created
        self.assertTrue(User.objects.filter(email='newuser@example.com').exists())
        
        # Verification email should be sent
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Verify your UberPast account', mail.outbox[0].subject)
    
    def test_register_view_post_invalid(self):
        """Test registration view with invalid POST data."""
        form_data = {
            'email': 'invalid-email',
            'password1': 'complexpass123',
            'password2': 'differentpass123'
        }
        response = self.client.post(reverse('auth:register'), data=form_data)
        
        # Should return form with errors
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address')
    
    def test_login_view_get(self):
        """Test login view GET request."""
        response = self.client.get(reverse('auth:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign in to your account')
        self.assertContains(response, 'UberPast')
    
    def test_login_view_post_valid(self):
        """Test login view with valid credentials."""
        form_data = {
            'username': 'test@example.com',
            'password': 'testpass123'
        }
        response = self.client.post(reverse('auth:login'), data=form_data)
        
        # Should redirect to dashboard
        self.assertEqual(response.status_code, 302)
        
        # User should be logged in
        user = User.objects.get(email='test@example.com')
        self.assertIsNotNone(user.last_login)
    
    def test_login_view_post_invalid(self):
        """Test login view with invalid credentials."""
        form_data = {
            'username': 'test@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(reverse('auth:login'), data=form_data)
        
        # Should return form with errors
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please enter a correct')
    
    def test_logout_view(self):
        """Test logout view."""
        # Login first
        self.client.login(email='test@example.com', password='testpass123')
        
        response = self.client.post(reverse('auth:logout'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('home'))
    
    def test_password_reset_request_view_get(self):
        """Test password reset request view GET."""
        response = self.client.get(reverse('auth:password-reset-request'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Reset your password')
    
    def test_password_reset_request_view_post_valid(self):
        """Test password reset request with valid email."""
        form_data = {'email': 'test@example.com'}
        response = self.client.post(reverse('auth:password-reset-request'), data=form_data)
        
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('auth:login'))
        
        # Reset email should be sent
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Reset your UberPast password', mail.outbox[0].subject)
        
        # Token should be created
        self.assertTrue(PasswordResetToken.objects.filter(user=self.user).exists())
    
    def test_password_reset_confirm_view_valid_token(self):
        """Test password reset confirm with valid token."""
        token = PasswordResetToken.create_for_user(self.user)
        
        response = self.client.get(
            reverse('auth:password-reset-confirm', kwargs={'token': token.token})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'New Password')
    
    def test_password_reset_confirm_view_invalid_token(self):
        """Test password reset confirm with invalid token."""
        response = self.client.get(
            reverse('auth:password-reset-confirm', kwargs={'token': 'invalid-token'})
        )
        self.assertEqual(response.status_code, 404)
