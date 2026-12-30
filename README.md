# GATE CSE Preparation Tracker

A local-first GATE CSE study workspace with a React dashboard, Express API, and SQLite as the live data store. Existing tracker records remain in `gate_cse_tracker.db`; the API opens that same project-root database and creates missing feature tables without replacing existing tables or rows.

## Features

- Dashboard with saved focus-session history, streak, GATE exam countdown, separate daily-log and focus-timer totals, weekly chart, subject accuracy, recent logs, and planner summaries.
- Overview daily activity summary with a selectable date, separate totals for daily-log study time and completed focus-session time, and the individual entries for that day.
- Focus timer with saved subject/topic sessions, an expandable searchable saved-topic library, and early-save support; strict focus mode adds fullscreen, removes pause/stop controls, and requests a screen wake lock where supported. The timer continues if you switch apps, but a browser app cannot block Windows shortcuts or app switching.
- Daily study entries accept arbitrary non-negative decimal hours, preserve that precision in totals and history, and include topic deadlines with edit/delete controls, automatic PYQ accuracy calculation, and searchable/filterable history.
- Dedicated subject insights with accuracy analysis, practice trends, and next-step recommendations.
- Topic-level analysis combining study logs, focus sessions, DPPs, subject tests, and mock tests.
- Global search across logs, tests, notes, DPPs, and planner sessions with date filters.
- Monthly calendar planner with estimated durations, optional start/end time slots, optional study links, date-specific details, edit support, and automatic daily-entry logging when a session is completed.
- Overview planner summary can be filtered to a selected date, shows that day's planned/completed counts, and lets you complete sessions or open their study links.
- Spaced-revision reminders with configurable intervals, due-topic reminders on the Overview, and a one-click action to reschedule after review.
- Mock-test mistake journal linked to saved mock attempts, including mistake type, reason, correct approach, and an action to create a revision task in Pending DPPs.
- Weekly study goals for hours, topics, PYQs, and tests, with actuals calculated from saved logs, focus sessions, and test records plus a progress review.
- Editable DPP assignments, practice-test attempts, and full mock results, with completion controls for DPPs.
- Date-based planner with priorities and completion states.
- Topic notes with video and resource links.
- Subject reports, weak-topic identification, CSV export, and a print-ready PDF export with charts.
- Subject suggestions include Aptitude Maths, Engineering Maths, and Discrete Maths; saved topics are suggested from existing tracker records.

## Run locally

Requirements: Node.js 18+ and npm.

```powershell
npm install
npm --prefix backend install
npm --prefix frontend install
npm run dev
```

The React app runs at `http://localhost:5173` and the SQLite-backed API at `http://localhost:5001`. The root `npm run dev` starts both processes. For a production build, run `npm run build` and then `npm start`; Express serves the built frontend and API together.

On Windows, you can also double-click `run-app.bat` in the project folder to start both the frontend and backend. Keep the command window open while using the app; press Ctrl+C in that window to stop both services. Install dependencies first with `npm install`, `npm --prefix backend install`, and `npm --prefix frontend install` if they have not already been installed.

The API uses `gate_cse_tracker.db` at the repository root by default. Set `SQLITE_DB_PATH` to use a different existing SQLite file, `PORT` to change the API port, or `APP_TIME_ZONE` to change the date-only calendar timezone (defaults to `Asia/Kolkata`). Do not remove the database file if you want to keep your study history.

## API overview

- `GET /api/dashboard`
- `GET, POST, PUT, DELETE /api/daily-logs`
- `GET, POST, DELETE /api/mock-tests`
- `GET, POST, DELETE /api/practice-tests`
- `GET, POST, PATCH, DELETE /api/pending-dpps`
- `GET, POST, PATCH, DELETE /api/planner-events`
- `GET, POST /api/focus-sessions`
- `GET /api/topics`
- `GET /api/topic-analysis`
- `GET, POST, PATCH, DELETE /api/topic-reviews`
- `GET, POST, DELETE /api/mock-mistakes`
- `POST /api/mock-mistakes/:id/create-task`
- `GET, PUT /api/weekly-goals`
- `PUT /api/settings/gate-date`
- `GET, POST, PATCH, DELETE /api/topic-deadlines`
- `GET, POST, PUT, DELETE /api/notes` (saving an existing subject/topic updates that note)
- `GET /api/reports`
- `GET /api/health`

All feature data is read from and written to the same SQLite database used by the original app.
