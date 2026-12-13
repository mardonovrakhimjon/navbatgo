# NavbatGo — Online Navbat Olish Tizimi (Backend)

**NavbatGo** — sartaroshxonalar, ta'mirlash ustaxonalari, xususiy repetitorlar va boshqa xizmat ko'rsatuvchilar uchun **online navbat band qilish** tizimining backend qismi. FastAPI, SQLAlchemy 2.0, PostgreSQL, Alembic va aiogram 3.x asosida qurilgan.

---

## Texnologiyalar

- **Python 3.11+**
- **FastAPI** — REST API va avtomatik Swagger/OpenAPI hujjatlari (`/docs`, `/redoc`, `/openapi.json`)
- **PostgreSQL + SQLAlchemy 2.0** — `Mapped`, `mapped_column`, `select()`, sync `Session`, `SELECT ... FOR UPDATE` va partial unique index
- **Alembic** — ma'lumotlar bazasi migratsiyalari
- **Pydantic v2 + pydantic-settings** — kirish/chiqish sxemalari va `.env` konfiguratsiyasi
- **PyJWT + pwdlib (Argon2)** — JWT (`access_token`, `refresh_token`) autentifikatsiya
- **aiogram 3.x + httpx** — Telegram bot va background xabarnomalar (T1–T4)
- **pytest + ruff** — avtomatik testlar (concurrency testi bilan) va linter

---

## Loyiha Tuzilmasi

```text
navbatgo/
├── app/
│   ├── main.py                  # FastAPI app, CORS, BusinessError handler, /health
│   ├── core/                    # config.py, database.py, security.py, exceptions.py
│   ├── models/                  # User, ServiceProvider, Service, WorkingHours, TimeSlot, Appointment
│   ├── schemas/                 # Pydantic v2 kirish/chiqish sxemalari va Page[T]
│   ├── api/
│   │   ├── deps.py              # get_current_user, require_role, get_current_provider
│   │   └── v1/                  # auth, provider, catalog, appointments, telegram
│   ├── services/                # auth_service, provider_service, slot_service, catalog_service, booking_service, telegram_service
│   ├── notifications/           # telegram.py (httpx + BackgroundTasks), messages.py (T1-T4)
│   └── jobs/                    # send_reminders.py (cron), seed.py (namunaviy ma'lumotlar)
├── alembic/                     # Migratsiya skriptlari
├── bot/                         # aiogram 3.x Telegram bot (main.py, handlers.py, api_client.py)
├── tests/                       # pytest test to'plami
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## Muhit O'zgaruvchilari (`.env`)

Loyihani ishga tushirishdan oldin `.env.example` dan nusxa oling (`cp .env.example .env`) va qiymatlarni to'ldiring:

| O'zgaruvchi | Tavsifi |
| --- | --- |
| `APP_NAME` | Ilova nomi (`NavbatGo`) |
| `DEBUG` | Production'da `false` bo'lishi shart |
| `TIMEZONE` | Vaqt zonasi (`Asia/Tashkent`) |
| `DATABASE_URL` | PostgreSQL ulanish manzili (`postgresql+psycopg://...`) |
| `TEST_DATABASE_URL` | Test bazasi manzili (`navbatgo_test`) |
| `JWT_SECRET_KEY` | JWT imzolash uchun uzun maxfiy kalit |
| `JWT_ALGORITHM` | Token algoritmi (`HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token muddati (daqiqa) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token muddati (kun) |
| `CORS_ORIGINS` | Ruxsat etilgan frontend manzillari (vergul bilan) |
| `TELEGRAM_BOT_TOKEN` | `@BotFather` dan olingan bot tokeni |
| `TELEGRAM_BOT_USERNAME` | Bot username'i (`@` belgisiz) |
| `BOT_API_SECRET` | Bot → Backend `/telegram/confirm` uchun `X-Bot-Secret` kaliti |
| `BACKEND_API_URL` | Bot murojaat qiladigan API manzili (`http://localhost:8000/api/v1`) |
| `REMINDER_MINUTES_BEFORE` | Uchrashuvdan necha daqiqa oldin eslatma yuborilishi (`120`) |

---

## Lokal Ishga Tushirish

```bash
# 1. Virtual muhit yaratish va faollashtirish
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Kutubxonalarni o'rnatish
pip install -r requirements.txt

# 3. Muhit o'zgaruvchilarini sozlash
cp .env.example .env

# 4. PostgreSQL bazalarini yaratish
createdb navbatgo
createdb navbatgo_test

# 5. Migratsiyalarni qo'llash
alembic upgrade head

# 6. (Ixtiyoriy) Namunaviy ma'lumotlarni yuklash
python -m app.jobs.seed

# 7. API serverni ishga tushirish
uvicorn app.main:app --reload

# 8. Telegram botni alohida terminalda ishga tushirish
python -m bot.main

# 9. Eslatmalar skriptini ishga tushirish (cron orqali har 5 daqiqada)
python -m app.jobs.send_reminders
```

### Docker orqali ishga tushirish

```bash
cp .env.example .env
docker compose up --build -d
```

---

## API Endpointlar (`/api/v1`)

Swagger UI: `http://localhost:8000/docs` · ReDoc: `http://localhost:8000/redoc` · Health: `GET /health`

| Guruh | Method | Endpoint | Tavsif |
| --- | --- | --- | --- |
| **Health** | `GET` | `/health` | Server holati (`{"status": "ok"}`) |
| **Auth** | `POST` | `/api/v1/auth/register` | Ro'yxatdan o'tish (`client` / `provider`) |
| **Auth** | `POST` | `/api/v1/auth/login` | Email + parol → JWT tokenlar |
| **Auth** | `POST` | `/api/v1/auth/refresh` | Tokenni yangilash |
| **Auth** | `GET` / `PATCH` | `/api/v1/auth/me` | Joriy profilni ko'rish / tahrirlash |
| **Provider** | `POST` / `GET` / `PATCH` | `/api/v1/provider/profile` | Biznes profili boshqaruvi |
| **Provider** | `GET` / `POST` / `PATCH` / `DELETE` | `/api/v1/provider/services` | Xizmatlar CRUD |
| **Provider** | `GET` / `PUT` | `/api/v1/provider/working-hours` | Haftalik ish vaqti (7 kun) |
| **Provider** | `GET` / `POST` / `PATCH` / `DELETE` | `/api/v1/provider/slots` | Slotlarni qo'lda boshqarish |
| **Provider** | `POST` | `/api/v1/provider/slots/generate` | Ish vaqti asosida idempotent generatsiya |
| **Provider** | `GET` | `/api/v1/provider/appointments` | Provider navbatlari (`?status=&date=`) |
| **Provider** | `POST` | `/api/v1/provider/appointments/{id}/confirm` | Navbatni tasdiqlash (`pending` → `confirmed`) |
| **Provider** | `POST` | `/api/v1/provider/appointments/{id}/cancel` | Navbatni bekor qilish (`reason` majburiy) |
| **Catalog** | `GET` | `/api/v1/providers` | Faol provider'lar (`?category=&search=&page=&size=`) |
| **Catalog** | `GET` | `/api/v1/providers/{id}` | Provider tafsiloti |
| **Catalog** | `GET` | `/api/v1/providers/{id}/services` | Faol xizmatlar |
| **Catalog** | `GET` | `/api/v1/providers/{id}/slots` | Bo'sh va kelajakdagi slotlar (`?date=&service_id=`) |
| **Appointments** | `POST` | `/api/v1/appointments` | Navbat band qilish (`SELECT ... FOR UPDATE`) |
| **Appointments** | `GET` | `/api/v1/appointments/my` | Mijoz navbatlari tarixi (`?status=&page=&size=`) |
| **Appointments** | `GET` | `/api/v1/appointments/{id}` | Bitta navbat tafsiloti |
| **Appointments** | `POST` | `/api/v1/appointments/{id}/cancel` | Mijoz tomonidan bekor qilish |
| **Telegram** | `POST` | `/api/v1/telegram/link` | Botni bog'lash havolasi |
| **Telegram** | `POST` | `/api/v1/telegram/confirm` | Bot orqali bog'lash (`X-Bot-Secret`) |

---

## Arxitektura Diagrammalari

### Navbat Holatlari (`AppointmentStatus`)

```mermaid
stateDiagram-v2
    [*] --> pending: Mijoz band qildi
    pending --> confirmed: Provider tasdiqladi
    pending --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> completed: Provider bajarildi deb belgiladi
    cancelled --> [*]
    completed --> [*]
```

### Ma'lumotlar Bazasi (ER)

```mermaid
erDiagram
    USER ||--o| SERVICE_PROVIDER : "provider profili"
    USER ||--o{ APPOINTMENT : "mijoz"
    SERVICE_PROVIDER ||--o{ SERVICE : "xizmatlar"
    SERVICE_PROVIDER ||--o{ WORKING_HOURS : "ish vaqti"
    SERVICE_PROVIDER ||--o{ TIME_SLOT : "slotlar"
    SERVICE_PROVIDER ||--o{ APPOINTMENT : "navbatlar"
    SERVICE ||--o{ APPOINTMENT : "xizmat"
    TIME_SLOT ||--o{ APPOINTMENT : "vaqt sloti"
```

---

## Testlash va Sifat Tekshiruvi

```bash
# Linter
ruff check .

# Barcha testlar (jumladan parallel band qilish threading testi)
pytest -v
```

---

## Deployment Checklist

- [x] `DEBUG=false` production muhitida sozlanadi.
- [x] `JWT_SECRET_KEY` va `BOT_API_SECRET` faqat muhit o'zgaruvchilarida saqlanadi.
- [x] `alembic upgrade head` orqali migratsiyalar qo'llanadi.
- [x] Production server: `gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:8000` (`--reload` siz).
- [x] `/health` va `/docs` endpointlari mavjud, CORS sozlangan.
- [x] Telegram bot (`python -m bot.main`) va eslatmalar cron job'i (`python -m app.jobs.send_reminders`) alohida ishga tushiriladi.
