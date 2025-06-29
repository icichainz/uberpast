Absolutely! Here’s how you would **break down the UberPast spec into smaller, actionable prompts** for each key feature area. Each prompt is structured for maximum clarity, so you can feed it directly to Claude (or any other coding assistant) and get useful, focused code.

---

## **1. User Authentication & Account Management**

### **Models**

> Implement Django models and signals for User accounts. Extend AbstractUser to support future profile data. Include a flag for email verification.

### **Views**

> Write Django views for registration, login, logout, password reset, and email verification. Use class-based views where possible.

### **HTMX Endpoints**

> Implement HTMX-compatible endpoints for login and registration modals (form submit, error display, and success).

### **Tests**

> Write unit tests for user creation, login, logout, password reset, and email verification flows.

---

## **2. Teams & Organization Workspaces**

### **Models**

> Create models for Team, TeamMembership, and TeamInvitation. Teams have owners, admins, members, and viewers. Model the relationships and permissions.

### **Views**

> Implement views to create a team, invite users, join a team, manage team members, and switch between teams.

### **HTMX Endpoints**

> Implement HTMX endpoints for inline team management (invite, accept, remove member).

### **Tests**

> Write tests for creating teams, inviting, joining, role assignment, and permissions.

---

## **3. Paste Management**

### **Models**

> Write a model for Paste with fields: title, content, syntax (language), is\_markdown, created\_by, team, created\_at, updated\_at, expiration, is\_password\_protected, password\_hash, folder, tags, and unique\_url. Add support for versioning.

### **Views**

> Implement CRUD views for pastes (list, detail, create, edit, delete). Ensure permissions: only owners/teams can edit/delete. Add search and filtering by tag/folder.

### **HTMX Endpoints**

> Create HTMX endpoints for:
>
> * Paste creation (inline form)
> * Edit/preview (live Markdown/code preview)
> * Delete/restore
> * Tag/folder management (add/remove in-place)

### **Tests**

> Write tests for paste creation, editing, deleting, versioning, searching, and permissions.

---

## **4. Real-time Collaboration (Django Channels)**

### **Channels/Consumers**

> Implement a Django Channels consumer for real-time paste editing. When multiple users edit the same paste, synchronize changes (start with basic text sync). Include a basic locking mechanism.

### **HTMX Endpoints**

> Provide an endpoint to fetch real-time updates for a paste (e.g., live cursor, user presence).

### **Tests**

> Write async tests to ensure real-time sync works with multiple users.

---

## **5. Permissions & Sharing**

### **Models**

> Extend the Paste model or create a related model to manage sharing settings: private, public, shared, password-protected, expiration, restrict by IP.

### **Views**

> Implement views to change sharing status, generate shareable URLs, and handle password/expiration.

### **HTMX Endpoints**

> Add HTMX endpoints for sharing modals, copying links, setting/removing passwords, and setting expiration in-place.

### **Tests**

> Write tests for sharing scenarios, including permission escalation and link expiration.

---

## **6. API & Integrations**

### **API Endpoints**

> Implement Django REST Framework endpoints for all major resources: users, teams, pastes, team members, search.

### **API Auth**

> Create API key/token authentication for users/teams.

### **Tests**

> Write tests for all API endpoints, including auth and rate-limiting.

---

## **7. Interactivity & Frontend (Alpine.js/HTMX)**

### **Templates**

> Design Django templates using TailwindCSS. Include modal dialogs for creating, editing, sharing, and deleting pastes.

### **HTMX Endpoints**

> Implement HTMX endpoints for all interactive UI: form modals, notifications, inline search/filter, and live updating elements.

### **Alpine.js**

> Add Alpine.js scripts for real-time preview, toggles, dynamic forms, and transitions.

---

## **8. Payment & Billing (Stripe)**

### **Models**

> Set up models for Subscription, Plan, and PaymentHistory, linked to User or Team.

### **Views**

> Implement views for subscription management, plan selection, and Stripe checkout. Webhook view for payment updates.

### **HTMX Endpoints**

> Add HTMX endpoints for plan change, cancellation, and invoice download.

### **Tests**

> Write tests for billing flows, including Stripe webhook handling.

---

## **9. Security & Compliance**

### **Code Security**

> Ensure all user input is validated and sanitized. Use Django’s security features: CSRF, XSS prevention, secure password hashing, and HTTPS enforcement.

### **GDPR**

> Implement endpoints for data export and account deletion.

### **Tests**

> Add tests for data export, account deletion, and access control.

---

## **10. Admin & Monitoring**

### **Admin**

> Register all relevant models in Django admin. Configure search, filters, and inlines for usability.

### **Metrics**

> Implement a dashboard view for basic metrics: active users, pastes, teams, usage.

### **Tests**

> Write tests for admin access and metrics endpoint.

---

## **Project Setup & Deployment**

### **Docker**

> Write a Dockerfile and docker-compose.yml for local and production deployment. Include setup for Django, Channels, PostgreSQL, Redis, and nginx or Caddy as a reverse proxy.

### **Environment**

> Document all necessary environment variables for secrets, DB, Redis, Stripe, etc.

### **Readme**

> Provide a README with installation, migration, and usage instructions.

---

## **How to Use These Prompts**

* **Start with models:** Give the model prompt to Claude, review and refine the code.
* **Continue with views, endpoints, and tests:** For each feature, use the respective prompts one at a time.
* **Iterate:** If you need a piece refactored or extended (e.g., add SSO to auth), just clarify with your AI assistant.
* **Combine:** For complex features (like real-time collab), prompt for models first, then consumers, then frontend integration.


