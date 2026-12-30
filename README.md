# GATE CSE Preparation Tracker

A local-first study workspace for GATE CSE preparation. It combines a React dashboard, an Express API, and SQLite storage to help you plan study sessions, log progress, track mock tests, and identify weak topics.

## Features

- Dashboard, study streak, GATE countdown, and weekly study trend
- Calendar-based study planner with priorities, time slots, links, and notes
- Focus timer with strict fullscreen mode and completed-session history
- Daily study logs with hours, PYQs, accuracy, and topic deadlines
- Mock tests, practice tests, DPP tracking, and mistake journals
- Topic analysis, weak-area reports, weekly goals, and spaced revision reminders
- Notes and resources with topic-based search
- CSV export and print-ready PDF reports
- Account login and local SQLite data storage

## Technology Stack

- **Frontend:** React 18, Vite, Recharts
- **Backend:** Node.js, Express
- **Database:** SQLite
- **Package management:** npm

## Requirements

Install the following before starting:

- [Node.js](https://nodejs.org/) 18 or newer
- npm 9 or newer (included with Node.js)
- Git

You can verify your tools:

```powershell
node --version
npm --version
git --version
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/hemmu3127/gate-cse-tracker.git
cd gate-cse-tracker
```

If you already downloaded the project, open a terminal in the project folder instead.

### 2. Install dependencies

On Windows:

```powershell
npm install
npm --prefix backend install
npm --prefix frontend install
```

For a reproducible installation from the lockfiles:

```powershell
npm ci
npm --prefix backend ci
npm --prefix frontend ci
```

### 3. Start the application

```powershell
npm run dev
```

Keep this terminal open. It starts both services:

| Service | Address |
| --- | --- |
| React frontend | http://localhost:5173 |
| Express API | http://localhost:5001 |

Open **http://localhost:5173** in your browser.

### Windows quick start

After installing dependencies once, double-click `run-app.bat` in the project folder. It starts the frontend and backend together.

To stop the application, press `Ctrl+C` in the terminal opened by `run-app.bat`.

## First Login

Create a new account from the registration screen, or sign in with the default local account created on first startup:

```text
Email: admin@gate.local
Password: gate123
```

Change the default credentials and authentication secret before exposing the app outside your own computer. See [Environment Variables](#environment-variables).

## Database and Data

The app uses a SQLite database stored at:

```text
gate_cse_tracker.db
```

The database is created automatically if it does not exist. Missing tables and columns are added on startup, and existing study records are preserved.

**Back up your data regularly**

1. Stop the application.
2. Copy `gate_cse_tracker.db` to a safe location.

Do not delete the database file if you want to keep your saved logs and progress.

## Environment Variables

Create a `.env` file in the project root if you need to customize the server.

```dotenv
PORT=5001
SQLITE_DB_PATH=gate_cse_tracker.db
APP_TIME_ZONE=Asia/Kolkata
JWT_SECRET=replace-with-a-long-random-secret
DEFAULT_USER_EMAIL=admin@gate.local
DEFAULT_USER_PASSWORD=gate123
DEFAULT_USER_NAME=Legacy User
```

| Variable | Purpose | Default |
| --- | --- | --- |
| `PORT` | Express API port | `5001` |
| `SQLITE_DB_PATH` | SQLite database path | Project-root `gate_cse_tracker.db` |
| `APP_TIME_ZONE` | Date-only calendar timezone | `Asia/Kolkata` |
| `JWT_SECRET` | Signs login sessions | Local development secret |
| `DEFAULT_USER_EMAIL` | Default account email | `admin@gate.local` |
| `DEFAULT_USER_PASSWORD` | Default account password | `gate123` |
| `DEFAULT_USER_NAME` | Default account name | `Legacy User` |

If `SQLITE_DB_PATH` is relative, it is resolved from the project root.

## Production-style Local Run

Create the frontend build, then start Express:

```powershell
npm run build
npm start
```

With the default settings, open **http://localhost:5001**. Express serves both the built React app and the API.

## Useful Commands

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start frontend and backend in development mode |
| `npm run dev:frontend` | Start only the React frontend |
| `npm run dev:backend` | Start only the Express backend |
| `npm run build` | Build the React frontend |
| `npm start` | Run the production-style Express server |

## API Health Check

Verify that the backend and database are available:

```powershell
curl http://localhost:5001/api/health
```

Expected response:

```json
{"ok":true,"database":"gate_cse_tracker.db"}
```

## Troubleshooting

### Port 5001 or 5173 is already in use

Stop the process using that port or choose a different API port:

```dotenv
PORT=5002
```

After changing `PORT`, restart both services.

### The frontend cannot reach the API

Confirm that both services are running and open:

- http://localhost:5173
- http://localhost:5001/api/health

Use `npm run dev` instead of starting only one service.

### `npm` or `node` is not recognized

Install or reinstall Node.js 18+, close and reopen the terminal, then verify:

```powershell
node --version
npm --version
```

### Native SQLite installation fails

Try a clean dependency install:

```powershell
rm -Recurse -Force node_modules, backend\node_modules, frontend\node_modules -ErrorAction SilentlyContinue
npm ci
npm --prefix backend ci
npm --prefix frontend ci
```

In PowerShell, `rm -Recurse -Force` is equivalent to targeted directory deletion. Verify the folder names before running cleanup commands.

### Login session or authentication errors

If you changed `JWT_SECRET` after logging in, log out and sign in again. You can also register a new account and continue with a fresh local profile.

## Project Structure

```text
gate-cse-tracker/
├── backend/
│   └── src/
│       └── server.js       # Express API and SQLite schema
├── frontend/
│   └── src/
│       ├── App.jsx         # React application
│       └── styles.css      # Interface styles
├── gate_cse_tracker.db     # Local SQLite database
├── package.json            # Root development scripts
├── run-app.bat             # Windows quick-start script
└── README.md
```

## Contributing

1. Create a branch.
2. Make focused changes.
3. Build the frontend with `npm run build`.
4. Test the app locally.
5. Commit and open a pull request.
