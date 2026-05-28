# Нукусский Государственный Технический Университет — Face ID MVP

MVP веб-платформы для ВУЗа с регистрацией пользователей, Face ID авторизацией в реальном времени, JWT-сессиями и личными кабинетами для студентов и преподавателей.

## Стек

Backend: Python 3.14, FastAPI, SQLAlchemy, SQLite, JWT на стандартной библиотеке Python, bcrypt, OpenCV, NumPy.

Frontend: React, Vite, TailwindCSS, Axios, React Router, browser webcam API.

Face ID: OpenCV Haar Cascade для поиска лица, OpenCV DCT + NumPy cosine similarity для локального embedding-сравнения.

## Структура

```text
face_auth_system/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── config.py
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── face/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

## Локальный запуск в VS Code

Откройте терминал в папке `face_auth_system`.

### Backend

Если используете уже созданный `venv` в корне проекта:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Если создаете новое окружение:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
copy .env.example .env
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

API будет доступен на `http://127.0.0.1:8000`.

### Frontend

Во втором терминале:

```powershell
cd frontend
npm install
npm run dev
```

Откройте `http://127.0.0.1:5173`.

## Docker

```powershell
docker compose up --build
```

Frontend: `http://127.0.0.1:5173`  
Backend: `http://127.0.0.1:8000`

## API

- `POST /register` — регистрация с фото лица и сохранением embedding.
- `POST /login` — резервный вход по email/password.
- `POST /face-login` — real-time Face ID по кадрам с веб-камеры.
- `GET /me` — текущий пользователь по JWT.
- `GET /students` — список студентов, доступен преподавателю.
- `GET /teachers` — список преподавателей.
- `GET /dashboard/stats` — данные кабинета.
- `GET /admin/summary` — сводка администратора: всего пользователей, онлайн, оффлайн, пользователи и последние логи.
- `GET /admin/logs` — журнал событий, доступен только роли `admin`.

## Face ID workflow

1. React получает поток через `navigator.mediaDevices.getUserMedia()`.
2. При регистрации компонент камеры делает JPEG snapshot.
3. Backend декодирует frame через OpenCV.
4. OpenCV Haar Cascade находит лицо.
5. Backend нормализует crop лица и строит DCT embedding.
6. Embedding сохраняется в поле `users.face_embedding`.
7. При входе frontend отправляет кадр каждые 900 мс.
8. Backend сравнивает embedding через cosine similarity.
9. Если similarity выше `FACE_MATCH_THRESHOLD=0.6`, генерируется JWT и пользователь попадает в dashboard.

## Demo accounts

При первом запуске создаются резервные password-login аккаунты:

```text
teacher@university.local / Teacher123!
student@university.local / Student123!
admin@university.local / Admin123!
```

Face ID для реальных пользователей создается через страницу регистрации, потому что embedding должен быть построен с веб-камеры конкретного человека.

## Настройки

Скопируйте `backend/.env.example` в `backend/.env` и поменяйте:

```text
JWT_SECRET_KEY=replace-with-a-long-random-secret
FACE_MATCH_THRESHOLD=0.6
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Для production нужно включить HTTPS, хранить biometric templates в защищенном хранилище, добавить consent flow и заменить SQLite на PostgreSQL.

## Админ-панель

Вход администратора:

```text
admin@university.local / Admin123!
```

После входа откройте `/dashboard`. Для роли `admin` отображается административная панель: общее количество пользователей, онлайн/оффлайн, список студентов, список преподавателей, время последней активности и журнал событий сайта.
