# Backend – PlapperDu API

Django REST Framework Backend für die PlapperDu Sprachentwicklungs-App.

## Tech Stack

| Component | Version | Description |
|-----------|---------|-------------|
| Django | 4.2.x | Web Framework |
| Django REST Framework | 3.16.x | REST API |
| SimpleJWT | 5.2.x | JWT Authentication |
| PostgreSQL | - | Production Database |
| SQLite | - | Local Development |
| psycopg2-binary | 2.9.9 | PostgreSQL Adapter |
| dj-database-url | 2.3.x | Database URL Parser |
| Pillow | 12.x | Image Processing |

---

## Quick Start (Local Development)

### 1. Virtual Environment Setup

```bash
# Create virtual environment
python3 -m venv .venv

# Activate (Linux/macOS)
source .venv/bin/activate

# Activate (Windows CMD)
.venv\Scripts\activate

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

### 4. Database Setup

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```

### 5. Initialize Data (Seed Commands & Fixtures)

Run these commands **in order** to populate the database:

```bash
# 1. Seed Family Roles (Leader, Editor, Viewer permissions)
python manage.py seed_roles

# 2. Initialize Milestones/Achievements (Gamification)
python manage.py init_milestones

# 3. Initialize Tutorial Screens
python manage.py init_tutorial

# 4. Load Content Fixtures
python manage.py loaddata content/fixtures/plapperdu_content.json

# 5. Load Challenge/Exercise Fixtures
python manage.py loaddata challenges/fixtures/initial_exercises.json

# 6. Load Notification Templates
python manage.py loaddata notifications/fixtures/templates.json

# 7. Load Daily Shorts (Notification content)
python manage.py loaddata notifications/fixtures/daily_shorts.json
```

**One-liner for convenience:**

```bash
python manage.py seed_roles && python manage.py init_milestones && python manage.py init_tutorial && python manage.py loaddata content/fixtures/plapperdu_content.json && python manage.py loaddata challenges/fixtures/initial_exercises.json && python manage.py loaddata notifications/fixtures/templates.json && python manage.py loaddata notifications/fixtures/daily_shorts.json
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver 0.0.0.0:8000
```

The API is now available at `http://localhost:8000/api/v1/`

---

## PostgreSQL Setup (Production)

### Server-Side PostgreSQL Installation (Ubuntu/Debian)

```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Create Database & User

```bash
# Enter PostgreSQL shell
sudo -u postgres psql
```

```sql
-- Create database
CREATE DATABASE imi_db;

-- Create user with password
CREATE USER imi_user WITH PASSWORD 'secure_password';

-- Optimize settings for Django
ALTER ROLE imi_user SET client_encoding TO 'utf8';
ALTER ROLE imi_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE imi_user SET timezone TO 'UTC';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE imi_db TO imi_user;

-- Required for Django migrations (PostgreSQL 15+)
\c imi_db
GRANT ALL ON SCHEMA public TO imi_user;

-- Exit
\q
```

### Production `.env` Configuration Changes

```env
# PostgreSQL Database
DATABASE_URL=postgres://imi_user:your_secure_password@localhost:5432/imi_db
```

### Deploy Migrations & Data

```bash
# Apply migrations to PostgreSQL
python manage.py migrate

# Load all seed data
python manage.py seed_roles
python manage.py init_milestones
python manage.py init_tutorial
python manage.py loaddata content/fixtures/plapperdu_content.json
python manage.py loaddata challenges/fixtures/initial_exercises.json
python manage.py loaddata notifications/fixtures/templates.json
python manage.py loaddata notifications/fixtures/daily_shorts.json

# Collect static files
# python manage.py collectstatic --noinput
```

---

## Management Commands Reference

| Command | App | Description |
|---------|-----|-------------|
| `python manage.py seed_roles` | families | Creates Leader, Editor, Viewer roles with permissions |
| `python manage.py init_milestones` | gamification | Initializes achievement milestones (bilingual DE/EN) |
| `python manage.py init_tutorial` | tutorial | Creates interactive tutorial screens |
| `python manage.py send_progress_reminders` | notifications | Sends email reminders (run via cron) |

## Fixtures Reference

| Fixture | App | Description |
|---------|-----|-------------|
| `content/fixtures/plapperdu_content.json` | content | Learning modules, chapters, steps |
| `challenges/fixtures/initial_exercises.json` | challenges | Weekly practice challenges |
| `notifications/fixtures/templates.json` | notifications | Email notification templates |
| `notifications/fixtures/daily_shorts.json` | notifications | Daily short notification content |

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/users/signup/` | Register new user |
| POST | `/api/v1/users/login/` | Login, returns JWT tokens |
| POST | `/api/v1/users/logout/` | Blacklist refresh token |
| POST | `/api/v1/users/token/refresh/` | Refresh access token |
| POST | `/api/v1/users/password-reset/` | Request password reset email |

### Onboarding
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/onboarding/status/` | Get onboarding completion status |
| POST | `/api/v1/onboarding/parent/complete/` | Complete parent onboarding |
| POST | `/api/v1/onboarding/submit/` | Submit child onboarding data |

### Core Resources
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/v1/families/` | Family management |
| GET/POST | `/api/v1/children/` | Child profiles |
| GET | `/api/v1/content/` | Learning modules |
| GET/POST | `/api/v1/challenges/` | Weekly challenges |
| GET/POST | `/api/v1/progress/` | Assessment history |
| GET/POST | `/api/v1/diary/` | Diary entries |
| GET | `/api/v1/gamification/` | Achievements & milestones |
| GET | `/api/v1/notifications/` | User notifications |
| GET | `/api/v1/tutorial/` | Tutorial screens |

### Admin
| URL | Description |
|-----|-------------|
| `/admin/` | Django Admin Panel |

---

## Cron Jobs (Production)

Add to crontab for automated tasks:

```bash
# Send weekly progress reminders (every Monday at 9:00 AM)
0 9 * * 1 cd /path/to/backend && /path/to/.venv/bin/python manage.py send_progress_reminders
```

---

## Project Structure

```
backend/
├── app/                    # Main Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── users/                  # User authentication & profiles
├── families/               # Family management & roles
├── children/               # Child profiles
├── onboarding/             # Onboarding flow
├── content/                # Learning modules
├── challenges/             # Weekly practice challenges
├── assessments/            # Progress assessments
├── diary/                  # Diary entries
├── gamification/           # Achievements & milestones
├── notifications/          # Notifications & reminders
├── tutorial/               # Interactive tutorial
├── media/                  # Uploaded files (avatars, images)
├── locale/                 # Translations (DE)
├── manage.py
├── requirements.txt
└── .env
```
