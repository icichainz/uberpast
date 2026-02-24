"""
Views for paste management in UberPast.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse, Http404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from django.conf import settings
import json

from .models import Paste, PasteView
from .forms import PasteCreateForm, PasteEditForm, PastePasswordForm


def paste_list(request):
    """List public pastes with pagination and search."""
    
    # Get search query
    search_query = request.GET.get('q', '').strip()
    
    # Base queryset - only public, non-expired pastes
    pastes = Paste.objects.filter(
        visibility=Paste.PUBLIC
    ).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
    ).select_related('author').order_by('-created_at')
    
    # Apply search if provided
    if search_query:
        pastes = pastes.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(language__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(pastes, 20)  # 20 pastes per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'total_count': paginator.count,
    }
    
    return render(request, 'pastes/paste_list.html', context)


def paste_create(request):
    """Create a new paste."""
    
    if request.method == 'POST':
        form = PasteCreateForm(request.POST, user=request.user)
        if form.is_valid():
            paste = form.save()
            messages.success(request, 'Paste created successfully!')
            return redirect('pastes:detail', slug=paste.slug)
    else:
        form = PasteCreateForm(user=request.user)
    
    context = {
        'form': form,
        'page_title': 'Create New Paste',
    }
    
    return render(request, 'pastes/paste_create.html', context)


def paste_detail(request, slug):
    """View a specific paste."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Check if paste is expired
    if paste.is_expired:
        raise Http404("This paste has expired.")
    
    # Check if user can view this paste
    if not paste.can_be_viewed_by(request.user):
        raise Http404("You don't have permission to view this paste.")
    
    # Handle password protection
    password_required = False
    if paste.is_password_protected:
        # Check if password was submitted
        if request.method == 'POST':
            password_form = PastePasswordForm(request.POST)
            if password_form.is_valid():
                entered_password = password_form.cleaned_data['password']
                if entered_password == paste.password:
                    # Store in session that password was entered for this paste
                    request.session[f'paste_password_{paste.slug}'] = True
                else:
                    messages.error(request, 'Invalid password.')
                    password_required = True
        else:
            # Check if password was already entered in this session
            if not request.session.get(f'paste_password_{paste.slug}'):
                password_required = True
        
        if password_required:
            password_form = PastePasswordForm()
            context = {
                'paste': paste,
                'password_form': password_form,
                'password_required': True,
            }
            return render(request, 'pastes/paste_password.html', context)
    
    # Track view if not the author
    if paste.author != request.user:
        # Get or create PasteView record
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Check if this IP already viewed this paste recently (within 1 hour)
        recent_view = PasteView.objects.filter(
            paste=paste,
            ip_address=ip_address,
            viewed_at__gte=timezone.now() - timezone.timedelta(hours=1)
        ).exists()
        
        if not recent_view:
            PasteView.objects.create(
                paste=paste,
                viewer=request.user if request.user.is_authenticated else None,
                ip_address=ip_address,
                user_agent=user_agent
            )
            # Increment view count
            paste.increment_view_count()
    
    # Check if user can edit this paste
    can_edit = paste.can_be_edited_by(request.user)
    
    context = {
        'paste': paste,
        'can_edit': can_edit,
        'page_title': paste.title or f'Paste {paste.slug}',
    }
    
    return render(request, 'pastes/paste_detail.html', context)


@login_required
def paste_edit(request, slug):
    """Edit an existing paste."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Check if user can edit this paste
    if not paste.can_be_edited_by(request.user):
        messages.error(request, "You don't have permission to edit this paste.")
        return redirect('pastes:detail', slug=paste.slug)
    
    if request.method == 'POST':
        form = PasteEditForm(request.POST, instance=paste)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paste updated successfully!')
            return redirect('pastes:detail', slug=paste.slug)
    else:
        form = PasteEditForm(instance=paste)
    
    context = {
        'form': form,
        'paste': paste,
        'page_title': f'Edit {paste.title or paste.slug}',
    }
    
    return render(request, 'pastes/paste_edit.html', context)


@login_required
def paste_delete(request, slug):
    """Delete a paste."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Check if user can edit (and therefore delete) this paste
    if not paste.can_be_edited_by(request.user):
        messages.error(request, "You don't have permission to delete this paste.")
        return redirect('pastes:detail', slug=paste.slug)
    
    if request.method == 'POST':
        title = paste.title or paste.slug
        paste.delete()
        messages.success(request, f'Paste "{title}" has been deleted.')
        return redirect('pastes:list')
    
    context = {
        'paste': paste,
        'page_title': f'Delete {paste.title or paste.slug}',
    }
    
    return render(request, 'pastes/paste_delete.html', context)


@login_required
def my_pastes(request):
    """List current user's pastes."""
    
    # Get user's pastes
    pastes = Paste.objects.filter(
        author=request.user
    ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(pastes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_count': paginator.count,
        'page_title': 'My Pastes',
    }
    
    return render(request, 'pastes/my_pastes.html', context)


def paste_raw(request, slug):
    """Return raw paste content."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Check if paste is expired
    if paste.is_expired:
        raise Http404("This paste has expired.")
    
    # Check if user can view this paste
    if not paste.can_be_viewed_by(request.user):
        raise Http404("You don't have permission to view this paste.")
    
    # Handle password protection
    if paste.is_password_protected:
        if not request.session.get(f'paste_password_{paste.slug}'):
            raise Http404("Password required to view this paste.")
    
    response = HttpResponse(paste.content, content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'inline; filename="{paste.slug}.txt"'
    return response


def paste_download(request, slug):
    """Download paste as a file."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Check if paste is expired
    if paste.is_expired:
        raise Http404("This paste has expired.")
    
    # Check if user can view this paste
    if not paste.can_be_viewed_by(request.user):
        raise Http404("You don't have permission to view this paste.")
    
    # Handle password protection
    if paste.is_password_protected:
        if not request.session.get(f'paste_password_{paste.slug}'):
            raise Http404("Password required to view this paste.")
    
    # Determine file extension based on language
    ext_map = {
        'python': 'py',
        'javascript': 'js',
        'typescript': 'ts',
        'html': 'html',
        'css': 'css',
        'scss': 'scss',
        'json': 'json',
        'xml': 'xml',
        'sql': 'sql',
        'bash': 'sh',
        'shell': 'sh',
        'java': 'java',
        'c': 'c',
        'cpp': 'cpp',
        'csharp': 'cs',
        'php': 'php',
        'ruby': 'rb',
        'go': 'go',
        'rust': 'rs',
        'swift': 'swift',
        'kotlin': 'kt',
        'dart': 'dart',
        'yaml': 'yml',
        'toml': 'toml',
        'ini': 'ini',
        'dockerfile': 'dockerfile',
        'markdown': 'md',
        'latex': 'tex',
    }
    
    extension = ext_map.get(paste.language, 'txt')
    filename = f"{paste.slug}.{extension}"
    
    response = HttpResponse(paste.content, content_type='application/octet-stream')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def paste_fork(request, slug):
    """Fork/clone an existing paste."""
    
    original_paste = get_object_or_404(Paste, slug=slug)
    
    # Check if user can view the original paste
    if not original_paste.can_be_viewed_by(request.user):
        messages.error(request, "You don't have permission to fork this paste.")
        return redirect('pastes:detail', slug=original_paste.slug)
    
    # Create a new paste with the same content
    if request.method == 'POST':
        form = PasteCreateForm(request.POST, user=request.user)
        if form.is_valid():
            new_paste = form.save()
            
            # Create fork relationship
            from .models import PasteFork
            PasteFork.objects.create(
                original=original_paste,
                fork=new_paste,
                forked_by=request.user
            )
            
            messages.success(request, f'Paste forked successfully!')
            return redirect('pastes:detail', slug=new_paste.slug)
    else:
        # Pre-populate form with original paste data
        initial_data = {
            'title': f"Fork of {original_paste.title}" if original_paste.title else f"Fork of {original_paste.slug}",
            'content': original_paste.content,
            'language': original_paste.language,
            'visibility': Paste.PUBLIC,  # Default to public for forks
            'expiration_choice': Paste.NEVER,  # Default to never expire
        }
        form = PasteCreateForm(initial=initial_data, user=request.user)
    
    context = {
        'form': form,
        'original_paste': original_paste,
        'page_title': f'Fork {original_paste.title or original_paste.slug}',
    }
    
    return render(request, 'pastes/paste_fork.html', context)


def get_client_ip(request):
    """Get the real IP address of the client."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@require_http_methods(["GET"])
def paste_embed(request, slug):
    """Return embeddable version of paste."""
    
    paste = get_object_or_404(Paste, slug=slug)
    
    # Only allow embedding of public pastes
    if paste.visibility != Paste.PUBLIC:
        raise Http404("This paste cannot be embedded.")
    
    # Check if paste is expired
    if paste.is_expired:
        raise Http404("This paste has expired.")
    
    context = {
        'paste': paste,
    }
    
    return render(request, 'pastes/paste_embed.html', context)