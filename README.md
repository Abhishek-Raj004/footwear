# Footwear Store eCommerce Platform

Production-ready full-stack Footwear eCommerce platform built with React, FastAPI, PostgreSQL, Docker, JWT Authentication, and RESTful APIs.

## Stack

- Backend: FastAPI + SQLAlchemy + PostgreSQL
- Frontend: React (Vite) + TailwindCSS
- Auth: JWT access/refresh + email verification + password reset
- RBAC: `customer`, `employee`, `admin`
- Payments: Stripe / Razorpay / COD
- Storage: S3-compatible (MinIO in local Docker)
- Deployment: Docker + Docker Compose

## Repository Structure

```text
backend/
  app/
    main.py
    core/
    models/
    schemas/
    routers/
    services/
    repositories/
    auth/
    utils/
    database/
  scripts/
frontend/
  src/
    pages/
    components/
    services/
    hooks/
    context/
    utils/
docker-compose.yml
```

## Role Rules Implemented

- Public registration creates **customer only**
- **Admin is created manually** via seed script (`backend/scripts/seed_admin.py`)
- **Employees can only be created by admin** (`POST /api/v1/admin/employees`)
- Employees receive activation link and set password before activation

## Backend Features

- Modular clean architecture (router -> service -> repository -> model)
- JWT auth with access + refresh tokens
- Email verification flow
- Forgot/reset password flow
- RBAC guards for admin/employee/customer
- Product catalog with filtering + sorting + low-stock flag
- Category management
- Wishlist and cart
- Checkout and order lifecycle statuses
- Shipment tracking and invoice URL stub
- Customer and employee management
- Coupons/discounts
- Blog + contact API
- Admin/employee analytics snapshot
- OpenAPI + Swagger (`/docs`) + ReDoc (`/redoc`)

## Frontend Features

- Responsive React + Tailwind UI
- Pages: Home, Shop, Product Details, Wishlist, Cart, Checkout, Order Tracking, Blog, About, Contact, Login, Register, User Dashboard, Admin Dashboard, Employee Dashboard
- Protected routes and role-based dashboards
- API service layer with JWT refresh interceptor
- Contact page includes embedded Google Map

## Quick Start (Docker)

```bash
docker compose up --build
```

### App URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Mail UI (MailHog): http://localhost:8025
- MinIO Console: http://localhost:9001

## Local Development (Without Docker)

### Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS
python -m scripts.seed_admin
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS
npm run dev
```

## Key Environment Variables

Backend (`backend/.env`):

- `DATABASE_URL`
- `SECRET_KEY`
- `CORS_ORIGINS_RAW`
- `SMTP_*`
- `S3_*`
- `STRIPE_*`
- `RAZORPAY_*`

Frontend (`frontend/.env`):

- `VITE_API_URL`

## Default Seeded Admin

Set these before running seed script (optional):

- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`
- `ADMIN_NAME`
- `ADMIN_PHONE`

If not provided:

- Email: `admin@footwearstore.com`
- Password: `ChangeMe@123`

## Production Notes

- Replace default secrets and passwords
- Use managed PostgreSQL, object storage, SMTP
- Enable HTTPS and reverse proxy (Nginx/Traefik)
- Add Alembic migration workflow for schema versioning
- Add background queue for emails/webhooks
- Add monitoring, tracing, and centralized logging
