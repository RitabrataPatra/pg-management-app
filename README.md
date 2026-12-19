# PG Management System

A multi-tenant PG (Paying Guest) Management System built with Django REST Framework and PostgreSQL.

## Features

### Owner / Manager Portal

- Organization and property management
- Room and occupancy management
- Tenant management and room allocation
- Invoice generation and PDF downloads
- Payment recording and receipt generation
- Complaint management
- Announcements and notifications
- Dashboard with occupancy, billing and revenue statistics

### Tenant Portal

- Tenant registration and PG joining requests
- Personal profile and room details
- Invoice and payment history
- Tenant-initiated payments
- Complaint submission and tracking
- Announcements and notifications
- Personal dashboard

## Technology Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- JWT Authentication
- ReportLab
- drf-spectacular / Swagger UI

## Local Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd pg-tenant-admin/backend
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```cmd
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using your local PostgreSQL configuration.

Never commit real credentials or secret keys.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

## API Documentation

Swagger UI:

`http://127.0.0.1:8000/api/docs/`

OpenAPI Schema:

`http://127.0.0.1:8000/api/schema/`

## Important Notes

- The application uses organization-scoped access control.
- JWT authentication is used for API access.
- Payment processing currently uses simulated successful transactions. Real payment gateway integration is not yet implemented.
- Email delivery and automated scheduled invoice generation can be added in future iterations.

## Project Status

Backend APIs, tenant and owner workflows, notifications, billing, dashboards and interactive API documentation have been implemented. Frontend integration and deployment remain future milestones.
