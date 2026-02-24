"""
Forms for paste management in UberPast.
"""

from django import forms
from .models import Paste


class PasteCreateForm(forms.ModelForm):
    """Form for creating new pastes."""
    
    class Meta:
        model = Paste
        fields = ('title', 'content', 'language', 'visibility', 'expiration_choice', 'password', 'author_name')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
                'placeholder': 'Paste title (optional)',
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200 font-mono',
                'placeholder': 'Paste your code or text here...',
                'rows': 20,
                'id': 'paste-content',
            }),
            'language': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
            'visibility': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
            'expiration_choice': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
            'password': forms.PasswordInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
                'placeholder': 'Optional password protection',
            }),
            'author_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
                'placeholder': 'Your name (for anonymous pastes)',
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Language choices for syntax highlighting
        self.fields['language'].choices = [
            ('text', 'Plain Text'),
            ('python', 'Python'),
            ('javascript', 'JavaScript'),
            ('typescript', 'TypeScript'),
            ('html', 'HTML'),
            ('css', 'CSS'),
            ('scss', 'SCSS'),
            ('json', 'JSON'),
            ('xml', 'XML'),
            ('sql', 'SQL'),
            ('bash', 'Bash'),
            ('shell', 'Shell'),
            ('java', 'Java'),
            ('c', 'C'),
            ('cpp', 'C++'),
            ('csharp', 'C#'),
            ('php', 'PHP'),
            ('ruby', 'Ruby'),
            ('go', 'Go'),
            ('rust', 'Rust'),
            ('swift', 'Swift'),
            ('kotlin', 'Kotlin'),
            ('dart', 'Dart'),
            ('yaml', 'YAML'),
            ('toml', 'TOML'),
            ('ini', 'INI'),
            ('dockerfile', 'Dockerfile'),
            ('nginx', 'Nginx'),
            ('apache', 'Apache'),
            ('markdown', 'Markdown'),
            ('latex', 'LaTeX'),
        ]
        
        # If user is authenticated, hide author_name field
        if self.user and self.user.is_authenticated:
            self.fields['author_name'].widget = forms.HiddenInput()
            self.fields['author_name'].required = False
        else:
            # For anonymous users, make author_name optional but visible
            self.fields['author_name'].required = False
    
    def clean_content(self):
        content = self.cleaned_data.get('content')
        if not content or not content.strip():
            raise forms.ValidationError("Content cannot be empty.")
        return content
    
    def clean_password(self):
        password = self.cleaned_data.get('password')
        # For simplicity, we'll store passwords in plain text for now
        # In production, you'd want to hash them
        return password
    
    def save(self, commit=True):
        paste = super().save(commit=False)
        
        # Set author if user is authenticated
        if self.user and self.user.is_authenticated:
            paste.author = self.user
            paste.author_name = ''  # Clear author_name for authenticated users
        
        if commit:
            paste.save()
        
        return paste


class PasteEditForm(forms.ModelForm):
    """Form for editing existing pastes."""
    
    class Meta:
        model = Paste
        fields = ('title', 'content', 'language', 'visibility', 'expiration_choice')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
                'placeholder': 'Paste title (optional)',
            }),
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200 font-mono',
                'rows': 20,
                'id': 'paste-content',
            }),
            'language': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
            'visibility': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
            'expiration_choice': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Same language choices as create form
        self.fields['language'].choices = [
            ('text', 'Plain Text'),
            ('python', 'Python'),
            ('javascript', 'JavaScript'),
            ('typescript', 'TypeScript'),
            ('html', 'HTML'),
            ('css', 'CSS'),
            ('scss', 'SCSS'),
            ('json', 'JSON'),
            ('xml', 'XML'),
            ('sql', 'SQL'),
            ('bash', 'Bash'),
            ('shell', 'Shell'),
            ('java', 'Java'),
            ('c', 'C'),
            ('cpp', 'C++'),
            ('csharp', 'C#'),
            ('php', 'PHP'),
            ('ruby', 'Ruby'),
            ('go', 'Go'),
            ('rust', 'Rust'),
            ('swift', 'Swift'),
            ('kotlin', 'Kotlin'),
            ('dart', 'Dart'),
            ('yaml', 'YAML'),
            ('toml', 'TOML'),
            ('ini', 'INI'),
            ('dockerfile', 'Dockerfile'),
            ('nginx', 'Nginx'),
            ('apache', 'Apache'),
            ('markdown', 'Markdown'),
            ('latex', 'LaTeX'),
        ]
    
    def clean_content(self):
        content = self.cleaned_data.get('content')
        if not content or not content.strip():
            raise forms.ValidationError("Content cannot be empty.")
        return content


class PastePasswordForm(forms.Form):
    """Form for entering password to access protected paste."""
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-pink-500 focus:border-pink-500 transition-all duration-200',
            'placeholder': 'Enter paste password',
            'autofocus': True,
        })
    )