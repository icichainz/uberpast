# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

UberPast is a modern, collaborative pastebin SaaS application targeting developers and teams. Built with Django 5.0.11, it provides secure, real-time collaborative editing similar to Google Docs for code snippets, logs, and documentation.

### Core Features
- **Real-time Collaboration**: Multiple users can edit pastes simultaneously with live synchronization
- **Team Workspaces**: Role-based permissions (owner, admin, member, viewer) with shared folders
- **Advanced Paste Management**: Syntax highlighting, Markdown support, version history, password protection, expiration settings
- **Comprehensive Sharing**: Private, shared via secure links, or public pastes with optional IP restrictions
- **SaaS Model**: Stripe integration with Free/Pro/Team tiers and subscription management
- **Security Focus**: Encryption at rest, GDPR compliance, audit logs, rate limiting
- **Full API**: REST endpoints with API keys, webhooks, and potential Slack/Discord integration

### Technology Stack
- **Backend**: Django + Django Channels for WebSocket real-time features
- **Database**: PostgreSQL with Redis for real-time state and caching
- **Frontend**: Server-side rendering with HTMX + Alpine.js (no heavy JavaScript frameworks)
- **Styling**: TailwindCSS for responsive design
- **Payments**: Stripe integration for recurring billing

## Development Commands

```bash
# Development server (using custom script)
./devserver.sh

# Standard Django development server
cd uberpast && python manage.py runserver

# Database migrations
cd uberpast && python manage.py makemigrations
cd uberpast && python manage.py migrate

# Django admin
cd uberpast && python manage.py createsuperuser

# Django shell
cd uberpast && python manage.py shell
```

## Architecture

### Core Structure
- **Django Project**: Located in `uberpast/` directory
- **Apps**: Planned modular apps for users, teams, pastes, payments (not yet created)
- **Database**: PostgreSQL (production), SQLite3 (current development)
- **Cache/Real-time**: Redis with Django Channels for collaboration
- **Frontend**: Server-side rendering + HTMX for interactivity

### Key Files
- `uberpast/uberpast/settings.py` - Django configuration
- `uberpast/manage.py` - Django management commands
- `prompts/base_prompt.md` - Comprehensive project specification
- `.devcontainer/` - Development environment setup

### Planned App Structure
1. **Users App**: Authentication (email/password + social auth), email verification, user profiles
2. **Teams App**: Team creation/management, role-based permissions, email invitations, workspaces
3. **Pastes App**: CRUD operations, syntax highlighting, Markdown support, version history, tagging/folders, search
4. **Payments App**: Stripe integration, subscription tiers, billing management, webhooks
5. **API App**: REST endpoints, API authentication, rate limiting, webhooks

## Development Environment

### DevContainer (Recommended)
The project includes a complete DevContainer setup with:
- Python 3.11
- PostgreSQL database
- Redis for caching/real-time features
- Node.js for potential frontend tooling

### Manual Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r uberpast/requirements.txt
cd uberpast && python manage.py migrate
```

## Important Implementation Guidelines

### Frontend Approach
- Use Django templates with HTMX for dynamic interactions
- Alpine.js for lightweight client-side behavior
- TailwindCSS for styling
- Avoid heavy JavaScript frameworks

### Security Requirements
- Implement encryption at rest for sensitive pastes
- GDPR compliance for user data
- Rate limiting for API endpoints
- Secure authentication and session management

### Database Design
- Use PostgreSQL features (JSONB, full-text search)
- Implement soft deletes for user content
- Design for multi-tenancy (teams/workspaces)

### Real-time Features
- Django Channels for WebSocket connections
- Redis for real-time state management
- Collaborative editing similar to Google Docs

## Implementation Priority & Roadmap

### **Phase 1: Foundation & Public Interface (Weeks 1-2)**
1. **Landing Page & Public Interface**
   - Marketing homepage with feature showcase and pricing
   - Public paste viewing for shared/anonymous pastes
   - Responsive design with TailwindCSS

2. **User Authentication & Account Management**
   - Custom User model with email verification
   - Registration/login with HTMX modals from landing page
   - Password reset functionality

3. **Basic Paste Management**
   - Core Paste model with CRUD operations
   - Anonymous and authenticated paste creation
   - Basic syntax highlighting and Markdown support

4. **Core Frontend Templates**
   - Django templates with HTMX integration
   - Alpine.js for interactive components
   - Modal dialogs and form submissions

### **Phase 2: Collaboration Foundation (Weeks 3-4)**
5. **Teams & Organization Workspaces**
   - Team model with role-based permissions
   - Member management and email invitations
   - Inline team management UI

6. **Permissions & Sharing**
   - Private/public/shared paste settings
   - Password protection and secure URLs
   - Access control and sharing modals

### **Phase 3: Real-time & Advanced Features (Weeks 5-6)**
7. **Real-time Collaboration**
   - Django Channels WebSocket consumers
   - Live paste editing with user presence
   - Multi-user synchronization

8. **Advanced Paste Features**
   - Version history and diff viewing
   - Tags/folders organization
   - Full-text search and filtering

### **Phase 4: SaaS Business Model (Weeks 7-8)**
9. **Payment & Billing**
   - Stripe integration with webhook handling
   - Subscription management and checkout flows
   - Pricing page integration

10. **Usage Limits & Tier Management**
    - Usage tracking and plan limitations
    - Feature gating middleware
    - Upgrade prompts and usage dashboard

### **Phase 5: API & Polish (Week 9+)**
11. **API & Integrations**
    - REST API with authentication
    - API documentation
    - Rate limiting and webhook support

12. **Admin & Analytics**
    - Django admin configuration
    - Usage metrics and conversion tracking
    - Monitoring dashboard

13. **Security & Compliance**
    - Security hardening and input validation
    - GDPR compliance features
    - Privacy policy and legal pages

### Key Implementation Guidelines

- **Atomic Development**: Build each feature as self-contained, testable modules
- **Landing Page First**: Establish public presence and conversion funnel early
- **No Heavy Frontend**: Use HTMX for dynamic interactions instead of SPAs
- **Real-time First**: All collaborative features should work via WebSockets
- **Security by Design**: Encrypt sensitive data, validate all inputs, implement proper permissions
- **API-Driven**: Expose all functionality via REST API for integrations

## **MANDATORY: Git Branch Strategy**

**YOU MUST CREATE A SEPARATE BRANCH FOR EVERY MAIN FEATURE IMPLEMENTATION:**

### Branch Creation Rules
- Create a new branch for each major feature before starting implementation
- Use descriptive branch names: `feature/landing-page`, `feature/user-auth`, `feature/paste-management`, etc.
- Branch from `main` for each new feature
- Only merge to `main` when the feature is completely implemented and tested

### Branch Workflow
```bash
# Create and switch to feature branch
git checkout -b feature/[feature-name]

# Work on feature implementation
# Make commits as you develop

# When feature is complete, merge to main
git checkout main
git merge feature/[feature-name]
git branch -d feature/[feature-name]  # Optional: delete feature branch
```

### Feature Branch Requirements
- Each branch must contain:
  - Complete feature implementation (models, views, templates, tests)
  - All related HTMX endpoints and frontend components
  - Comprehensive tests for the feature
  - Updated documentation if needed

**This branching strategy is MANDATORY and must be followed for all feature development to maintain clean git history and enable proper code review.**

## Current Status

The project is in initial setup phase with basic Django structure. Implementation should follow the detailed breakdown in `prompts/prompt_detailled.md` which provides specific prompts for each feature area (models, views, HTMX endpoints, tests) to ensure systematic development.