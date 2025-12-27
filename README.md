# FacebookLikeApp — Realtime Chat Social Network (FastAPI + Next.js)

A full-stack **realtime 1-on-1 chat social network MVP**, built to demonstrate modern backend + frontend engineering:
authentication, relational data modeling, REST APIs, WebSockets, proxying, and real-time UI updates.

This project was intentionally built **without external chat services** (no Firebase, no Pusher) — everything runs on your own backend.

---

## ✨ Features

### Authentication
- User registration & login
- Secure password hashing (bcrypt)
- JWT access tokens
- Protected API routes

### Social & Messaging
- Browse all users
- Start or reuse a **1-on-1 DM conversation**
- Realtime messaging using **WebSockets**
- Message persistence (SQLite)
- Live updates without page refresh

### Developer-Focused
- API documentation via Swagger
- Clean project separation (backend / frontend)
- REST API proxy to avoid CORS
- WebSocket proxy that works locally, on LAN, and via ngrok

---

## 🧠 Tech Stack

### Backend
- **Python**
- **FastAPI**
- **SQLAlchemy**
- **SQLite**
- **JWT Authentication**
- **WebSockets (Uvicorn)**

### Frontend
- **Next.js (App Router)**
- **TypeScript**
- **Tailwind CSS**
- **WebSocket client**
- REST + WS proxy through Next

---

## 📁 Project Structure



FacebookLikeAPP/
│
├── backend/
│ └── app/
│ ├── main.py
│ ├── models.py
│ ├── schemas.py
│ ├── core/
│ ├── db/
│ ├── services/
│ └── ws/
│
├── frontend/
│ └── src/
│ ├── app/
│ ├── lib/
│ └── styles/
│
└── README.md




---

## 🚀 Running Locally

### 1️⃣ Backend Setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000


Backend runs at:

http://127.0.0.1:8000

Swagger Docs: http://127.0.0.1:8000/docs

cd frontend

npm install

npm run dev -- --hostname 0.0.0.0 --port 3000

Frontend runs at:

http://localhost:3000

http://<LAN-IP>:3000 (for other devices on same Wi-Fi)

🔁 How Proxying Works (Important)
REST API Proxy

Frontend never calls the backend directly.

All REST calls go through:

/api/*

Handled by:

frontend/src/app/api/[...path]/route.ts


Which proxies requests to:

http://127.0.0.1:8000


This completely avoids CORS issues.

WebSocket Proxy

WebSockets cannot go through API routes.

Instead, they are proxied using next.config.ts:

{
  source: "/ws",
  destination: "http://127.0.0.1:8000/ws",
}


Frontend connects using same-origin WebSocket:

ws(s)://<frontend-host>/ws?token=...


This works for:

localhost

LAN (other devices)

ngrok

production-style hosting

💬 WebSocket Flow

User logs in → receives JWT

Frontend opens:

ws(s)://<host>/ws?token=<JWT>


Backend validates token

Messages sent using:

{
  "type": "message.send",
  "conversation_id": 1,
  "body": "Hello"
}


Backend broadcasts message.new to both users

🌍 Demo Over Internet (ngrok)

This project supports temporary public demos using ngrok.

Start Frontend
npm run dev -- --hostname 0.0.0.0 --port 3000

Start Backend
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Start ngrok
ngrok http http://localhost:3000


Open the generated HTTPS URL and:

Register 2 users

Start a DM

Send messages in realtime

WebSockets work correctly through ngrok thanks to:

Same-origin WS

Next.js rewrite proxy

🔐 API Overview
Auth

POST /auth/register

POST /auth/login

Users

GET /users (JWT required)

Conversations

POST /conversations

GET /conversations/{id}/messages

WebSocket

GET /ws?token=JWT

🧪 Known Dev Notes

SQLite is used for simplicity

Database auto-creates on first run

JWT expiration requires re-login

WebSocket reconnect handled by page reload (MVP scope)

🛣️ Future Improvements

Inbox / conversation list UI

Typing indicators

Read receipts

User profiles & avatars

PostgreSQL + Alembic migrations

Production deployment (Render / Fly.io / Vercel)

🎯 Why This Project Matters (CV)

This project demonstrates:

Full authentication flow

Relational DB design

Realtime systems with WebSockets

Reverse proxying (REST + WS)

Debugging CORS / networking / tunneling issues

Modern React + Next.js patterns

📜 License

MIT


---