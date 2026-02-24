"""
URL configuration for paste management in UberPast.
"""

from django.urls import path
from . import views

app_name = 'pastes'

urlpatterns = [
    # List and browse
    path('', views.paste_list, name='list',),
    path('my/', views.my_pastes, name='my_pastes',),

    # Create
    path('new/', views.paste_create, name='create',),

    # Detail and actions
    path('<str:slug>/', views.paste_detail, name='detail',),
    path('<str:slug>/edit/', views.paste_edit, name='edit',),
    path('<str:slug>/delete/', views.paste_delete, name='delete',),
    path('<str:slug>/fork/', views.paste_fork, name='fork',),

    # Raw and download
    path('<str:slug>/raw/', views.paste_raw, name='raw',),
    path('<str:slug>/download/', views.paste_download, name='download',),

    # Embed
    path('<str:slug>/embed/', views.paste_embed, name='embed',),
]
