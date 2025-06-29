

**PROMPT TO IMPLEMENT UBERPAST — COLLABORATIVE PASTEBIN SAAS**

---

You are to implement **UberPast**: a modern, collaborative, and secure pastebin SaaS for developers and teams.

## **General Context**

* **Stack**: Django (core backend), Django Channels (real-time features), PostgreSQL (database), Redis (cache/realtime), Alpine.js & HTMX (frontend interactivity), TailwindCSS (styling, optional).
* **Target**: SaaS offering for individuals, teams, and enterprises, focused on secure, collaborative, persistent sharing of code snippets, logs, and docs.
* **AI Pair**: You will be using Claude and similar LLMs to speed up code writing. Generate atomic, modular code for each part, always following Django best practices.

---

## **Key Features to Implement**

### **1. User Authentication & Account Management**

* Email/password login, signup, password reset.
* Social auth (Google, GitHub) as optional stretch.
* Email verification.
* User profile page.

### **2. Teams & Organization Workspaces**

* Users can create/join teams.
* Teams have shared workspaces/folders.
* Role-based permissions: owner, admin, member, viewer.
* Team invitation via email.

### **3. Paste Management**

* Create/edit/delete pastes with:

  * Syntax highlighting (choose a JS library for this).
  * Support for code, Markdown, plaintext.
  * Paste expiration options: 1h, 1d, 1w, never.
  * Password-protected pastes.
  * Folder/tags for organizing pastes.
* Full-text search and filters (per user/team).
* Upload file attachments (optional).

### **4. Real-time Collaboration**

* Multiple users can edit a paste simultaneously (Google Docs style).
* Use Django Channels for real-time WebSocket sync.
* Live cursor & selection indication (for stretch goal).
* Real-time commenting & inline annotation (in MVP, just basic comments).
* Version history with diff view and ability to revert.

### **5. Permissions & Sharing**

* Each paste can be:

  * Private (only owner/team)
  * Shared (specific users or via secure link)
  * Public (anyone with the link)
* Password and/or expiration can be set on any paste.
* Secure unique URLs for sharing.
* Optionally, restrict access by IP or SSO (enterprise).

### **6. API & Integrations**

* REST API endpoints for all CRUD operations (user, paste, team, search).
* API keys for users/teams.
* Webhooks (for stretch).
* Slack/Discord integration to share pastes (for stretch).

### **7. Interactivity & Frontend**

* Use Django templates for server rendering.
* Use Alpine.js and HTMX for all interactive UI:

  * Paste editing & preview (live Markdown/Code)
  * Modal dialogs for paste settings, sharing, etc.
  * Real-time updates (comments, changes) without full page reload.
  * Notifications and toasts for user actions.
* Mobile-responsive design.

### **8. Payment & Billing (SaaS)**

* Stripe integration for recurring billing.
* Free tier (limited pastes/storage/teams), Pro and Team plans.
* Admin dashboard for subscription management.

### **9. Security & Compliance**

* All sensitive data encrypted at rest.
* Secure password storage (Django default).
* Audit logs for pastes (creation/edit/history).
* GDPR compliance features (export/delete user data).
* CSRF, rate limiting, anti-spam protections.

### **10. Admin & Monitoring**

* Django admin panel: manage users, teams, pastes.
* Basic metrics dashboard (users, teams, pastes, usage).
* Error logging and alerting.

---

## **Implementation Guidelines**

* **Code Structure**: Organize as a modular Django project with separate apps for users, teams, pastes, payments, etc.
* **Use Django Channels** for all real-time features. WebSockets should update paste contents and comments live.
* **Persist** all core data in PostgreSQL; use Redis for real-time state and caching.
* **HTMX/Alpine.js**: All UI interactivity (modals, in-place editing, live search) should be powered by HTMX or Alpine.js, not heavy SPAs.
* **Styling**: Use TailwindCSS (or Bootstrap if you prefer) for fast, modern UI.
* **Testing**: Write unit and integration tests for all critical flows (auth, pastes, team collaboration).
* **Deployment**: Containerize with Docker; provide dev and production Dockerfiles. Use environment variables for all secrets/config.

---

## **Deliverables / Acceptance Criteria**

* All above features should be implemented, tested, and documented.
* Clean, readable code with comments for all major components.
* Basic user onboarding flow, guided tour or help page.
* Public GitHub repo with README and quickstart guide.
* Deployment scripts for Docker Compose (local) and basic instructions for cloud deployment (e.g., Heroku, DigitalOcean).

---

## **Implementation Plan**

* Begin by scaffolding the Django project and apps.
* Implement user authentication and core models.
* Set up team/workspace logic and permissions.
* Implement paste CRUD, syntax highlighting, Markdown preview.
* Add real-time collaboration using Django Channels and Redis.
* Enhance frontend interactivity with HTMX/Alpine.js.
* Add team and API features, billing, and admin.
* Focus on security, testing, and documentation.

---

## **Example Prompt to Start with Claude**

> “Implement a Django model for a collaborative pastebin paste. Each paste belongs to a user or team, supports Markdown or code with syntax highlighting, has a title, content, expiration, and can be password-protected. Add version history and a unique shareable URL for each paste. Write tests and admin config as well.”

---

## **What To Do Next**

* Use this prompt as a spec. For each feature, break it down into smaller prompts (models, views, channels, HTMX endpoints, tests).
* When using Claude, provide context (this spec), then ask for one feature or file at a time.
* Focus on modular, testable code and iteratively build up the system.

