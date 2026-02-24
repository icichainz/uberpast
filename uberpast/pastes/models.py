"""
Models for paste management in UberPast.
"""

import uuid
import secrets
from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Paste(models.Model):
    """Core paste model for storing code snippets and text content."""
    
    # Visibility choices
    PUBLIC = 'public'
    UNLISTED = 'unlisted'
    PRIVATE = 'private'
    
    VISIBILITY_CHOICES = [
        (PUBLIC, 'Public'),
        (UNLISTED, 'Unlisted'),
        (PRIVATE, 'Private'),
    ]
    
    # Expiration choices
    NEVER = 'never'
    HOUR_1 = '1h'
    HOUR_24 = '24h'
    WEEK_1 = '1w'
    MONTH_1 = '1m'
    
    EXPIRATION_CHOICES = [
        (NEVER, 'Never'),
        (HOUR_1, '1 Hour'),
        (HOUR_24, '24 Hours'),
        (WEEK_1, '1 Week'),
        (MONTH_1, '1 Month'),
    ]
    
    # Core fields
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.CharField(max_length=12, unique=True, blank=True)
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField()
    
    # Metadata
    language = models.CharField(max_length=50, default='text', blank=True)
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default=PUBLIC)
    expires_at = models.DateTimeField(null=True, blank=True)
    expiration_choice = models.CharField(max_length=10, choices=EXPIRATION_CHOICES, default=NEVER)
    
    # User and authentication
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='pastes')
    author_name = models.CharField(max_length=100, blank=True)  # For anonymous pastes
    password = models.CharField(max_length=128, blank=True)  # Optional password protection
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Statistics
    view_count = models.PositiveIntegerField(default=0)
    
    # Content metadata
    line_count = models.PositiveIntegerField(default=0)
    char_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'pastes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['author', '-created_at']),
            models.Index(fields=['visibility', '-created_at']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        if self.title:
            return self.title
        return f"Paste {self.slug}"
    
    def save(self, *args, **kwargs):
        # Generate unique slug if not provided
        if not self.slug:
            self.slug = self.generate_unique_slug()
        
        # Update content metadata
        self.char_count = len(self.content)
        self.line_count = self.content.count('\n') + 1 if self.content else 0
        
        # Set expiration date based on choice
        if self.expiration_choice != self.NEVER and not self.expires_at:
            self.expires_at = self.calculate_expiration_date()
        elif self.expiration_choice == self.NEVER:
            self.expires_at = None
            
        super().save(*args, **kwargs)
    
    def generate_unique_slug(self):
        """Generate a unique slug for the paste."""
        while True:
            # Generate a random 8-character slug
            slug = secrets.token_urlsafe(6)[:8]
            if not Paste.objects.filter(slug=slug).exists():
                return slug
    
    def calculate_expiration_date(self):
        """Calculate expiration date based on expiration choice."""
        now = timezone.now()
        
        if self.expiration_choice == self.HOUR_1:
            return now + timedelta(hours=1)
        elif self.expiration_choice == self.HOUR_24:
            return now + timedelta(hours=24)
        elif self.expiration_choice == self.WEEK_1:
            return now + timedelta(weeks=1)
        elif self.expiration_choice == self.MONTH_1:
            return now + timedelta(days=30)
        
        return None
    
    @property
    def is_expired(self):
        """Check if the paste has expired."""
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at
    
    @property
    def is_anonymous(self):
        """Check if the paste was created anonymously."""
        return self.author is None
    
    @property
    def display_author(self):
        """Get display name for the paste author."""
        if self.author:
            return self.author.display_name
        return self.author_name or 'Anonymous'
    
    @property
    def is_password_protected(self):
        """Check if the paste is password protected."""
        return bool(self.password)
    
    @property
    def size_formatted(self):
        """Get formatted file size."""
        if self.char_count < 1024:
            return f"{self.char_count} B"
        elif self.char_count < 1024 * 1024:
            return f"{self.char_count / 1024:.1f} KB"
        else:
            return f"{self.char_count / (1024 * 1024):.1f} MB"
    
    @property
    def time_until_expiration(self):
        """Get human-readable time until expiration."""
        if not self.expires_at:
            return None
            
        now = timezone.now()
        if self.expires_at <= now:
            return "Expired"
            
        delta = self.expires_at - now
        
        if delta.days > 0:
            return f"{delta.days} day{'s' if delta.days != 1 else ''}"
        elif delta.seconds > 3600:
            hours = delta.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''}"
        elif delta.seconds > 60:
            minutes = delta.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''}"
        else:
            return "Less than a minute"
    
    def can_be_viewed_by(self, user):
        """Check if a user can view this paste."""
        # Expired pastes cannot be viewed
        if self.is_expired:
            return False
            
        # Private pastes can only be viewed by the author
        if self.visibility == self.PRIVATE:
            return self.author == user
            
        # Public and unlisted pastes can be viewed by anyone
        return True
    
    def can_be_edited_by(self, user):
        """Check if a user can edit this paste."""
        # Only the author can edit their paste
        if self.author:
            return self.author == user
        
        # Anonymous pastes cannot be edited (for now)
        return False
    
    def increment_view_count(self):
        """Increment the view count for this paste."""
        Paste.objects.filter(pk=self.pk).update(view_count=models.F('view_count') + 1)
        self.refresh_from_db(fields=['view_count'])
    
    def get_absolute_url(self):
        """Get the absolute URL for this paste."""
        return reverse('pastes:detail', kwargs={'slug': self.slug})


class PasteView(models.Model):
    """Track paste views for analytics."""
    
    paste = models.ForeignKey(Paste, on_delete=models.CASCADE, related_name='views')
    viewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    viewed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'paste_views'
        indexes = [
            models.Index(fields=['paste', '-viewed_at']),
            models.Index(fields=['ip_address', '-viewed_at']),
        ]
    
    def __str__(self):
        return f"View of {self.paste.slug} at {self.viewed_at}"


class PasteFork(models.Model):
    """Track paste forks/clones."""
    
    original = models.ForeignKey(Paste, on_delete=models.CASCADE, related_name='forks')
    fork = models.ForeignKey(Paste, on_delete=models.CASCADE, related_name='forked_from')
    forked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    forked_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'paste_forks'
        unique_together = ['original', 'fork']
    
    def __str__(self):
        return f"Fork of {self.original.slug} -> {self.fork.slug}"
