# PrimeTrade Task Manager

A **scalable REST API** with JWT authentication, role-based access control, and a modern frontend dashboard — built with **FastAPI** (Python) and **Vanilla JS**.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## ✨ Features

### Backend
- 🔐 **JWT Authentication** with bcrypt password hashing
- 👥 **Role-Based Access Control** (User / Admin)
- ✅ **Task CRUD** with pagination, filtering & search
- 📦 **API Versioning** (`/api/v1/...`)
- 🛡️ **Input validation & sanitization** (Pydantic + Bleach)
- 📚 **Swagger & ReDoc** auto-generated documentation
- 🏗️ **Scalable project structure** (services, models, schemas, middleware)
- 📝 **Structured logging** throughout
- 🐳 **Docker & Docker Compose** ready

### Frontend
- 🎨 Premium dark-themed UI with glassmorphism
- 📝 Register & login with password strength indicator
- 📋 Task dashboard with stats, search, and filters
- ✏️ Full CRUD operations via modals
- 🔔 Toast notifications for all API responses
- 📱 Fully responsive design

---

## 🏗️ Project Structure

```
PrimeTrade Backend/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Pydantic settings
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── api/v1/
│   │   │   ├── router.py        # v1 router aggregator
│   │   │   ├── auth.py          # Auth endpoints
│   │   │   ├── users.py         # User management (admin)
│   │   │   └── tasks.py         # Task CRUD endpoints
│   │   ├── models/
│   │   │   ├── user.py          # User ORM model
│   │   │   └── task.py          # Task ORM model
│   │   ├── schemas/
│   │   │   ├── user.py          # User validation schemas
│   │   │   └── task.py          # Task validation schemas
│   │   ├── services/
│   │   │   ├── auth.py          # Auth business logic
│   │   │   └── task.py          # Task business logic
│   │   ├── middleware/
│   │   │   └── auth.py          # JWT & RBAC dependencies
│   │   └── utils/
│   │       ├── security.py      # Hashing & JWT helpers
│   │       └── exceptions.py    # Custom HTTP exceptions
│   ├── tests/
│   │   ├── test_auth.py         # Auth test suite
│   │   └── test_tasks.py        # Task test suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
├── docker-compose.yml
├── PrimeTrade.postman_collection.json
├── SCALABILITY.md
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip

### Option A: Docker (PostgreSQL default)

```bash
docker-compose up --build
```

- Backend: http://localhost:8000
- Frontend: http://localhost:5500

### Option B: Local Dev (venv)

### 1. Clone & Setup Backend

```bash
git clone https://github.com/YOUR_USERNAME/primetrade-backend.git
cd primetrade-backend/backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env
```

### 2. Run the Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

If you are not running Postgres locally, update `DATABASE_URL` in `.env` to a SQLite URL (example: `sqlite:///./primetrade.db`).

The API will be available at: **http://localhost:8000**

### 3. Run the Frontend

Open `frontend/index.html` in a browser, or use a local server:

```bash
# Using Python's built-in server
cd frontend
python -m http.server 5500
```

Then visit: **http://localhost:5500**

### 4. Run Tests

```bash
cd backend
pytest tests/ -v
```

---

## 📚 API Documentation

Once the backend is running, visit:

| Docs | URL |
|------|-----|
| **Swagger UI** | http://localhost:8000/docs |
| **ReDoc** | http://localhost:8000/redoc |
| **Health Check** | http://localhost:8000/health |

### API Endpoints

#### Authentication
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/v1/auth/register` | Register new user | ❌ |
| `POST` | `/api/v1/auth/login` | Login & get JWT | ❌ |
| `GET` | `/api/v1/auth/me` | Get current user | ✅ |

#### Tasks
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/v1/tasks/` | Create a task | ✅ |
| `GET` | `/api/v1/tasks/` | List tasks (paginated) | ✅ |
| `GET` | `/api/v1/tasks/{id}` | Get single task | ✅ |
| `PUT` | `/api/v1/tasks/{id}` | Update a task | ✅ |
| `DELETE` | `/api/v1/tasks/{id}` | Delete a task | ✅ |

#### Users (Admin Only)
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/v1/users/` | List all users | 🔑 Admin |
| `GET` | `/api/v1/users/{id}` | Get user | 🔑 Admin |
| `PATCH` | `/api/v1/users/{id}` | Update role/status | 🔑 Admin |
| `DELETE` | `/api/v1/users/{id}` | Delete user | 🔑 Admin |

---

## 📦 Postman Collection

Import [PrimeTrade.postman_collection.json](PrimeTrade.postman_collection.json) into Postman to test all endpoints.

---

## 🔐 Security Features

- **bcrypt** password hashing (never stores plaintext)
- **JWT** tokens with configurable expiration
- **Input sanitization** via Bleach (XSS prevention)
- **Pydantic validation** on all request bodies
- **CORS** configured for specific origins (not wildcard)
- **Ownership enforcement** — users can only access their own tasks
- **Role-based guards** — admin-only endpoints are protected

---

## 🗄️ Database Schema

```sql
-- Users Table
CREATE TABLE users (
    id          VARCHAR(36) PRIMARY KEY,
    email       VARCHAR(255) UNIQUE NOT NULL,
    username    VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name   VARCHAR(200),
    role        ENUM('user', 'admin') DEFAULT 'user',
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  DATETIME NOT NULL,
    updated_at  DATETIME NOT NULL
);

-- Tasks Table
CREATE TABLE tasks (
    id          VARCHAR(36) PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    description TEXT,
    priority    ENUM('low','medium','high','critical') DEFAULT 'medium',
    status      ENUM('todo','in_progress','done','archived') DEFAULT 'todo',
    is_completed BOOLEAN DEFAULT FALSE,
    due_date    DATETIME,
    owner_id    VARCHAR(36) REFERENCES users(id) ON DELETE CASCADE,
    created_at  DATETIME NOT NULL,
    updated_at  DATETIME NOT NULL
);
```

---

## 📝 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+psycopg2://primetrade:primetrade@localhost:5432/primetrade` | Database connection string |
| `SECRET_KEY` | — | JWT signing secret (change in production!) |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Token expiry in minutes |
| `FRONTEND_URL` | `http://localhost:5500` | CORS allowed origin |
| `DEBUG` | `True` | Enable debug logging |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
