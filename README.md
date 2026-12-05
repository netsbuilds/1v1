# OnevOne — Real-Time MCQ Battles

OnevOne is a browser-based quiz platform for head-to-head multiple-choice matches. Players can create questions, challenge an opponent through a shared lobby, and follow their scores as a timed battle unfolds. The server validates answers and determines the result.

## Screenshots

### Battle lobby

Browse open challenges, send a join request, or create a match.

![OnevOne battle lobby](docs/screenshots/battle-lobby.png)

### Question bank

Create and manage questions or use the included 100-question English grammar bank.

![OnevOne question bank](docs/screenshots/question-bank.png)

### Leaderboard

Review player records and wins.

![OnevOne leaderboard](docs/screenshots/leaderboard.png)

## How a match works

1. A player creates a battle in the lobby.
2. Another player requests to join, and the host accepts the request.
3. Both players answer questions from the same match set. Answers and scores are tracked separately.
4. The battle ends after 10 minutes, when both players finish the set, or when a player reaches three incorrect answers. The server records the winner or a draw.

At least five questions are needed to start a battle. Each match selects up to 20 questions.

## Features

- User registration and JWT-based authentication
- Question bank with create, read, update, and delete operations
- Included English grammar question set, grouped by topic
- Lobby challenges, join requests, and host acceptance
- Pusher events for live updates, with periodic refresh as a fallback
- Server-side answer validation, timer, scoring, disqualification, and results
- Player leaderboard
- Responsive interface with a game-show-inspired theme

## Technology

- **Frontend:** React, Vite, plain CSS
- **Backend:** Django REST Framework
- **Database:** SQLite
- **Authentication:** JWT
- **Real-time events:** Pusher Channels

## Run locally

Use two PowerShell windows from the repository directory.

### 1. Configure and start the backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py load_english_grammar_questions
.\.venv\Scripts\python.exe manage.py runserver
```

The API runs at `http://localhost:8000`. The SQLite database is stored in `backend/db.sqlite3`. The question-bank import command can be run again safely; it skips questions already loaded.

### 2. Start the frontend

In a second PowerShell window:

```powershell
cd frontend
Copy-Item .env.example .env
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`, register two accounts in separate browser profiles, and create a battle from the lobby.

### Pusher configuration

Pusher is optional for local use. To enable live events, configure `PUSHER_APP_ID`, `PUSHER_KEY`, `PUSHER_SECRET`, and `PUSHER_CLUSTER` in `backend/.env`; set `VITE_PUSHER_KEY` and `VITE_PUSHER_CLUSTER` in `frontend/.env`. Keep the Pusher Secret on the backend only. Without Pusher credentials, the app remains usable through periodic refresh.

## Repository structure

```text
backend/
  accounts/       Registration, login, and user profile API
  battles/        Lobby, match rules, scoring, and results
  questions/      MCQ API, models, migrations, and seeded question data
  config/         Django settings and API routes
frontend/
  src/pages/      Authentication, lobby, question bank, battle, leaderboard
  src/services/   API and Pusher clients
  src/styles.css  Shared layout and component styles
  src/showtime.css Game-show theme and animations
docs/screenshots/ README screenshots
```
