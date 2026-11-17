# Tasks Frontend (React Native + Expo, web)

A React Native (Expo + react-native-web) frontend for the Django `tasks_mgmt` API.

## Run

```bash
# 1. Start Django (from class_practise/)
python manage.py runserver          # serves http://127.0.0.1:8000/api/

# 2. Start the web app (from class_practise/tasks_frontend/)
npm install
npm run web                         # opens http://localhost:8081
```

In development, the Metro dev server proxies `/api/*` to Django (see `metro.config.js`).
The browser then sees a single origin, so Django needs no CORS setup.
Set `DJANGO_URL=http://host:port` to point the proxy somewhere else.

For native devices, or for a static build (`npx expo export --platform web`) served apart from
Django, set `EXPO_PUBLIC_API_URL=http://<host>:8000/api`. Django then needs CORS enabled
(`django-cors-headers`) and the host added to `ALLOWED_HOSTS`.

Expo SDK 58 officially requires Node >= 22.13. It currently builds and runs on Node 20.19 with a warning.

## Features

- Sign up (`POST /api/users/`) and sign in (`POST /api/login/`)
- JWT stored in AsyncStorage (localStorage on web). The access token lasts 2 minutes and is refreshed
  automatically via `/api/token/refresh/` (handles refresh-token rotation)
- Task list with server-side pagination (`limit`/`offset`), title search, status filter, and created-date ordering
- Each user only sees and edits their own tasks (enforced by the backend)
- Create / edit / delete tasks and toggle completion

## Layout

```
App.tsx                     auth gate: AuthScreen vs TasksScreen
metro.config.js             dev proxy /api -> Django
src/api.ts                  fetch wrapper, token handling, endpoint functions
src/AuthContext.tsx         current user + login/logout
src/ui.tsx                  shared Button / Field / colors
src/screens/AuthScreen.tsx  login & signup
src/screens/TasksScreen.tsx list, filters, pagination
src/screens/TaskEditor.tsx  create/edit modal
```
