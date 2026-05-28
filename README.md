# 🚀 Flask API Starter

A production-ready REST API boilerplate with JWT authentication, MongoDB, full CRUD, Swagger docs, and Docker support.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?logo=flask&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

- **JWT Authentication** — Register, login, token refresh
- **User Management** — Profile CRUD with secure password hashing (bcrypt)
- **Items API** — Full CRUD with ownership, pagination, and search
- **Swagger Docs** — Auto-generated interactive API docs at `/apidocs`
- **MongoDB** — Async-ready with Flask-PyMongo
- **Docker** — One-command setup with Docker Compose
- **CORS** — Pre-configured for cross-origin requests
- **Error Handling** — Consistent JSON error responses
- **Input Validation** — Server-side validation on all endpoints

---

## 📋 API Endpoints

### Auth
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Create new account | No |
| POST | `/api/auth/login` | Login, get tokens | No |
| POST | `/api/auth/refresh` | Refresh access token | Yes |

### Users
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/users/me` | Get your profile | Yes |
| PUT | `/api/users/me` | Update your profile | Yes |
| DELETE | `/api/users/me` | Delete your account | Yes |
| GET | `/api/users/:id` | Get public profile | No |

### Items
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/items` | Create an item | Yes |
| GET | `/api/items` | List items (paginated) | No |
| GET | `/api/items/:id` | Get single item | No |
| PUT | `/api/items/:id` | Update item (owner) | Yes |
| DELETE | `/api/items/:id` | Delete item (owner) | Yes |

### System
| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/health` | Health check | No |

---

## 🚀 Quick Start

### Option 1: Docker (recommended)

```bash
git clone https://github.com/aymandev-1/flask-api-starter.git
cd flask-api-starter
docker compose up --build
```

API available at `http://localhost:5000`
Swagger docs at `http://localhost:5000/apidocs`

### Option 2: Manual

```bash
# Clone
git clone https://github.com/aymandev-1/flask-api-starter.git
cd flask-api-starter

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your MongoDB URI and secret keys

# Make sure MongoDB is running, then:
python run.py
```

---

## 📖 Usage Examples

### Register

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@example.com", "password": "securepass123"}'
```

Response:
```json
{
  "message": "User created successfully.",
  "user": { "id": "...", "username": "john", "email": "john@example.com" },
  "access_token": "eyJ...",
  "refresh_token": "eyJ..."
}
```

### Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "john@example.com", "password": "securepass123"}'
```

### Create an Item (authenticated)

```bash
curl -X POST http://localhost:5000/api/items \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"name": "My Project", "description": "A cool project", "tags": ["python", "api"]}'
```

### List Items (with pagination and search)

```bash
curl "http://localhost:5000/api/items?page=1&limit=10&search=project"
```

---

## 📁 Project Structure

```
flask-api-starter/
├── app/
│   ├── __init__.py          # App factory, extensions
│   ├── routes/
│   │   ├── auth.py          # Auth endpoints
│   │   ├── users.py         # User CRUD
│   │   ├── items.py         # Items CRUD
│   │   └── health.py        # Health check
│   ├── models/              # Data models (extensible)
│   ├── middleware/           # Custom middleware (extensible)
│   └── utils/               # Helpers (extensible)
├── run.py                   # Entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── .gitignore
```

---

## 🔒 Authentication

The API uses JWT (JSON Web Tokens):

1. Register or login to get an `access_token` and `refresh_token`
2. Include the access token in requests: `Authorization: Bearer <token>`
3. Access tokens expire after 1 hour — use `/api/auth/refresh` with the refresh token to get a new one

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

**Built by [aymandev-1](https://github.com/aymandev-1)**
