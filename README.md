# MusePilot — AI Creator Business Operating System

**Create Smarter. Grow Faster. Earn Better.**

MusePilot is a full-stack Creator Growth, Brand Collaboration, and Financial Intelligence platform built for Instagram creators, freelancers, and influencer management agencies.

## Architecture

- **Frontend Web (`frontend/`)**: React 18, Vite, TypeScript, Tailwind CSS v4, Framer Motion, Recharts, React Router, TanStack Query — styled with the **Rosewood Clay** design system (`#9A6164`, `#BCA89A`, `#E2CBC0`, `#F6F6EA`, `#352C29`, `DM Sans`).
- **Backend (`backend/`)**: Python, Django 5, Django REST Framework, PostgreSQL (SQLite dev fallback), Redis/Celery, Argon2 password hashing, rotating JWT refresh tokens, Fernet field encryption, ReportLab PDFs, OpenPyXL Excel exports.
- **AI & ML (`backend/ml/`, `backend/apps/ai_assistant/`)**: Chronological-split XGBoost / Random Forest performance predictor with TF-IDF caption features, explainable recommendation engine, and SQL+RAG AI Creator Business Assistant.
- **Mobile (`mobile/`)**: React Native + Expo TypeScript app sharing the same `/api/v1` Django REST contracts with `expo-secure-store` token storage and receipt camera/library upload.
- **Infrastructure (`docker-compose.yml`, `infra/`)**: Multi-container Docker Compose (PostgreSQL, Redis, Django, Celery Worker/Beat, Nginx Frontend, Prometheus, Grafana), Terraform AWS definitions, and GitHub Actions CI.

## Quick Start (Local Development)

### 1. Environment
Copy `.env.example` to `.env` and configure secrets (`DJANGO_SECRET_KEY`, `FIELD_ENCRYPTION_KEY`, optional `META_APP_ID`, `GEMINI_API_KEY`).

### 2. Backend
```bash
cd backend
python manage.py migrate
python manage.py runserver 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Mobile (Expo)
```bash
cd mobile
npm install
npx expo start
```

### 5. Docker Compose (Full Stack)
```bash
docker compose up --build
```

## Running Tests
- **Backend**: `cd backend && python manage.py test tests.test_musepilot -v 2`
- **Frontend**: `cd frontend && npm run build && npm test`
