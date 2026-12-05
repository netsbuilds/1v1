# 1V1 MCQ Battle

A real-time quiz duel built with React, Django REST Framework, SQLite, JWT authentication, and Pusher.

## Features

- Account registration and JWT sign-in
- Create, browse, edit, and delete MCQs
- Create open battles, request to join, and accept requests
- Live battle updates via Pusher, with REST endpoints as the source of truth
- Per-player answers, score and mistake tracking; battles end after 10 minutes or three wrong answers
- Results and leaderboard

## Run locally

### Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py load_english_grammar_questions
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

### Frontend

```powershell
cd frontend
Copy-Item .env.example .env
npm.cmd install
npm.cmd run dev
```

The frontend runs at `http://localhost:5173`; the API runs at `http://localhost:8000`. Configure matching Pusher credentials in both `.env` files to enable live events. Without credentials, the app remains usable through REST and periodic refresh.

Add at least five MCQs in the Question Bank before accepting a battle request. The server picks up to 20 questions for each duel.

## Project structure

```text
backend/     Django settings, account, question and battle APIs
frontend/    Vite React app, pages, API/Pusher services and plain CSS
```

## Game rules

The server starts a 10-minute clock when the owner accepts a join request. Each player receives one question at a time from the battle's fixed question set. Answers are validated server-side. Three incorrect answers disqualify that player; otherwise the higher score wins when time expires or all questions are answered. A tie is recorded as a draw.
