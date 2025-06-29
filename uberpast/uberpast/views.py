"""
Views for UberPast landing page and public interface.
"""

from django.shortcuts import render
from django.views.generic import TemplateView


class HomeView(TemplateView):
    """Landing page view with marketing content and features showcase."""
    template_name = 'landing/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'features': [
                {
                    'title': 'Real-time Collaboration',
                    'description': 'Edit pastes simultaneously with your team, just like Google Docs.',
                    'icon': 'users'
                },
                {
                    'title': 'Syntax Highlighting',
                    'description': 'Support for 100+ programming languages with smart highlighting.',
                    'icon': 'code'
                },
                {
                    'title': 'Team Workspaces',
                    'description': 'Organize your pastes in shared workspaces with role-based permissions.',
                    'icon': 'folder'
                },
                {
                    'title': 'Secure Sharing',
                    'description': 'Share privately, publicly, or with password protection and expiration.',
                    'icon': 'shield'
                },
                {
                    'title': 'Version History',
                    'description': 'Track changes and revert to previous versions with built-in diff view.',
                    'icon': 'history'
                },
                {
                    'title': 'Full API Access',
                    'description': 'Integrate with your workflow using our comprehensive REST API.',
                    'icon': 'api'
                }
            ],
            'pricing_tiers': [
                {
                    'name': 'Free',
                    'price': '$0',
                    'period': 'forever',
                    'features': [
                        '10 public pastes',
                        'Basic syntax highlighting',
                        'Community support',
                        '1 day paste expiration'
                    ],
                    'cta': 'Get Started',
                    'popular': False
                },
                {
                    'name': 'Pro',
                    'price': '$9',
                    'period': 'month',
                    'features': [
                        'Unlimited private pastes',
                        'Advanced syntax highlighting',
                        'Password protection',
                        'Custom expiration times',
                        'Version history',
                        'Priority support'
                    ],
                    'cta': 'Start Free Trial',
                    'popular': True
                },
                {
                    'name': 'Team',
                    'price': '$29',
                    'period': 'month',
                    'features': [
                        'Everything in Pro',
                        'Real-time collaboration',
                        'Team workspaces',
                        'Role-based permissions',
                        'API access',
                        'Advanced analytics',
                        'SSO integration'
                    ],
                    'cta': 'Start Free Trial',
                    'popular': False
                }
            ]
        })
        return context


def about_view(request):
    """About page view."""
    return render(request, 'landing/about.html')


def features_view(request):
    """Features page view."""
    return render(request, 'landing/features.html')


def pricing_view(request):
    """Pricing page view."""
    context = {
        'pricing_tiers': [
            {
                'name': 'Free',
                'price': '$0',
                'period': 'forever',
                'features': [
                    '10 public pastes',
                    'Basic syntax highlighting',
                    'Community support',
                    '1 day paste expiration'
                ],
                'cta': 'Get Started',
                'popular': False
            },
            {
                'name': 'Pro',
                'price': '$9',
                'period': 'month',
                'features': [
                    'Unlimited private pastes',
                    'Advanced syntax highlighting',
                    'Password protection',
                    'Custom expiration times',
                    'Version history',
                    'Priority support'
                ],
                'cta': 'Start Free Trial',
                'popular': True
            },
            {
                'name': 'Team',
                'price': '$29',
                'period': 'month',
                'features': [
                    'Everything in Pro',
                    'Real-time collaboration',
                    'Team workspaces',
                    'Role-based permissions',
                    'API access',
                    'Advanced analytics',
                    'SSO integration'
                ],
                'cta': 'Start Free Trial',
                'popular': False
            }
        ]
    }
    return render(request, 'landing/pricing.html', context)