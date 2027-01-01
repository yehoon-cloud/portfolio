# Creator Connect Hub

A full-stack web app that helps creators find collaborators, build profiles, and view performance insights. Built as a team project for the 2026 UIC Hackathon, where it placed 3rd.

I built the Network page (my connections), the Portfolio page updates, and fixes to the Dashboard.

## What it does

- Public discovery of creator profiles and featured content
- Email and password sign-in for the dashboard
- Onboarding that saves creator profiles to Firestore
- Analytics served from Firestore through an Express API

## Stack

- Frontend: Vite, React, TypeScript, Tailwind CSS, shadcn/ui
- Backend: Express (Node.js)
- Data and auth: Firebase Firestore and Firebase Authentication

## Structure

```
client/   Vite + React frontend
server/   Express API and Firestore scripts
```

## Setup

You need Node.js 20.19 or newer (22.12+ recommended), and a Firebase project with Firestore enabled.

1. Install dependencies from the repo root:
   ```bash
   npm install --workspaces
   ```
2. Copy the env templates and fill in your values:
   ```bash
   cp client/.env.example client/.env
   cp server/.env.example server/.env
   ```
   `FIREBASE_SERVICE_ACCOUNT_PATH` in `server/.env` should point to a Firebase service account JSON file that you download from your own Firebase project. Keep that file out of version control.

## Run

Start the API server in one terminal:

```bash
npm run dev:server
```

Start the frontend in another:

```bash
npm run dev
```

Open http://localhost:5173.

Optional sample data:

```bash
npm run seed
```
