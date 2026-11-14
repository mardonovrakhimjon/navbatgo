# NavbatGo — online navbat olish tizimi (Backend)

> **Backend Practice Program · 2-loyiha · MEDIUM daraja**
> Muddat: **12–16 kun** · Format: individual · Natija: ishlaydigan REST API + Telegram bot + deployment

Bu repozitoriy — **NavbatGo** loyihasining **faqat backend qismi** uchun. Frontend keyingi bosqichda alohida yaratiladi, shuning uchun bu yerda HTML sahifalar, template'lar yoki frontend kodi yozilmaydi. Sizning vazifangiz — frontend keyinchalik bemalol ulana oladigan, toza va hujjatlashtirilgan **REST API** yaratish.

Birinchi loyihada (**Evently**) siz Django + DRF bilan ishladingiz. Bu loyihada **FastAPI + SQLAlchemy** ishlatiladi: endi siz uchun ko‘p ishni framework emas, o‘zingiz bajarasiz — sessiyalar, migratsiyalar, ruxsatlar, xato formatlari.

---

## Mundarija

1. [Loyiha ssenariysi](#1-loyiha-ssenariysi)
2. [Loyiha maqsadi — nimani o‘rganasiz](#2-loyiha-maqsadi--nimani-organasiz)
3. [Loyiha chegarasi (scope)](#3-loyiha-chegarasi-scope)
4. [Texnologiyalar](#4-texnologiyalar)
5. [Django'dan FastAPI'ga — nima nimaga mos keladi](#5-djangodan-fastapiga--nima-nimaga-mos-keladi)
6. [Rollar va funksiyalar](#6-rollar-va-funksiyalar)
7. [Asosiy tushunchalar: ish vaqti, slot, navbat](#7-asosiy-tushunchalar-ish-vaqti-slot-navbat)
8. [Majburiy biznes qoidalari](#8-majburiy-biznes-qoidalari)
9. [Navbat holatlari (status lifecycle)](#9-navbat-holatlari-status-lifecycle)
10. [Database dizayni](#10-database-dizayni)
11. [API endpointlar](#11-api-endpointlar)
12. [Request / Response namunalari](#12-request--response-namunalari)
13. [Validation va xatolar](#13-validation-va-xatolar)
14. [Ruxsatlar (role-based access)](#14-ruxsatlar-role-based-access)
15. [Telegram bot](#15-telegram-bot)
16. [Tavsiya etilgan loyiha tuzilmasi](#16-tavsiya-etilgan-loyiha-tuzilmasi)
17. [Muhit o‘zgaruvchilari (.env)](#17-muhit-ozgaruvchilari-env)
18. [Loyihani ishga tushirish](#18-loyihani-ishga-tushirish)
19. [Testlash](#19-testlash)
20. [Deployment](#20-deployment)
21. [Kunlik ish rejasi](#21-kunlik-ish-rejasi)
22. [MVP'dan keyingi qo‘shimcha topshiriqlar](#22-mvpdan-keyingi-qoshimcha-topshiriqlar)
23. [Git bilan ishlash qoidalari](#23-git-bilan-ishlash-qoidalari)
24. [AI Agentlardan foydalanish qoidalari](#24-ai-agentlardan-foydalanish-qoidalari)
25. [Baholash mezonlari](#25-baholash-mezonlari)
26. [Loyiha himoyasi](#26-loyiha-himoyasi)
27. [Topshirish tartibi va yakuniy checklist](#27-topshirish-tartibi-va-yakuniy-checklist)
28. [Ko‘p uchraydigan xatolar va maslahatlar](#28-kop-uchraydigan-xatolar-va-maslahatlar)
29. [Foydali manbalar](#29-foydali-manbalar)

---

## 1. Loyiha ssenariysi

Sartaroshxona, kompyuter ta’mirlash ustaxonasi yoki xususiy repetitor — ularning barchasida bir xil muammo bor: mijozlar **telefon qilib vaqt so‘raydi**. Usta ish paytida telefonga javob bera olmaydi, vaqtlar daftarda yoziladi, ba’zan bir vaqtga ikki mijoz yozib qo‘yiladi, mijozlar esa uchrashuvni unutib qo‘yadi.

Ular quyidagini xohlaydi:

- **Xizmat ko‘rsatuvchi** o‘z xizmatlarini, narxlarini va ish vaqtini tizimga kiritadi.
- Tizim ish vaqti asosida **bo‘sh vaqt slotlarini** yaratadi.
- **Mijoz** telefon qilmasdan saytdan xizmatni va bo‘sh vaqtni tanlab, navbat band qiladi.
- Xizmat ko‘rsatuvchi navbatni **tasdiqlaydi** yoki **bekor qiladi**.
- Telegram bot ikkala tomonga ham xabar beradi va uchrashuvdan oldin **eslatma** yuboradi.

Siz — shu tizimning **backend developeri**siz.

---

## 2. Loyiha maqsadi — nimani o‘rganasiz

| Ko‘nikma | Loyihada qayerda uchraydi |
| --- | --- |
| **FastAPI** | Router'lar, dependency injection, response model'lar |
| **SQLAlchemy 2.0** | Modellar, relationship'lar, sessiyalar, tranzaksiyalar |
| **Alembic** | Migratsiyalarni qo‘lda boshqarish |
| **Pydantic v2** | Request/response sxemalari va validation |
| **Authentication** | JWT'ni o‘zingiz yozasiz (parol hash, token yaratish/tekshirish) |
| **Role-based access** | `client` va `provider` rollari, "faqat o‘ziniki" qoidasi |
| **Murakkabroq relationship** | 6 ta bog‘langan model |
| **Vaqt bilan ishlash** | Hafta kunlari, ish soatlari, slot generatsiyasi, timezone |
| **Concurrency** | Bir slotni ikki mijoz bir vaqtda band qila olmasligi |
| **Holatlar mashinasi** | Navbat statuslari va ruxsat etilgan o‘tishlar |
| **Integratsiya** | Telegram bot (aiogram), background task'lar |
| **Testing** | pytest + test bazasi |
| **Deployment** | Uvicorn/Gunicorn, migratsiyalar, cron |

---

## 3. Loyiha chegarasi (scope)

### ✅ Bu repoda qilinadi

- FastAPI asosidagi REST API.
- PostgreSQL + SQLAlchemy + Alembic.
- JWT authentication.
- Swagger / OpenAPI hujjatlari (FastAPI'da tayyor, lekin to‘ldirish sizning vazifangiz).
- Telegram bot (aiogram).
- Eslatmalarni yuborish mexanizmi.
- Avtomatik testlar.
- Deployment.

### ❌ Bu repoda qilinmaydi

- Frontend (React, Vue, HTML template va h.k.) — keyingi bosqichda alohida qilinadi.
- Online to‘lov.
- Bitta filialda bir nechta usta (xodim) — bitta `ServiceProvider` = bitta usta/joy.
- SMS yoki email yuborish (ixtiyoriy bonus).

> **Muhim:** API'ni **frontend developer uchun yozayotgandek** loyihalang: aniq maydon nomlari, bir xil javob formati, tushunarli xato xabarlari va to‘liq Swagger hujjati.

---

## 4. Texnologiyalar

### Majburiy

| Texnologiya | Vazifasi |
| --- | --- |
| **Python 3.11+** | Asosiy til |
| **FastAPI** | Web framework |
| **PostgreSQL** | Ma’lumotlar bazasi |
| **SQLAlchemy 2.0** | ORM (yangi `Mapped[...]` / `mapped_column` sintaksisi bilan) |
| **Alembic** | Migratsiyalar |
| **Pydantic v2** + **pydantic-settings** | Sxemalar va `.env` sozlamalari |
| **aiogram 3.x** | Telegram bot |
| **Swagger / OpenAPI** | `/docs` — FastAPI'da o‘rnatilgan |
| **Git / GitHub** | Versiyalarni boshqarish |

### Tavsiya etiladi

| Kutubxona | Vazifasi |
| --- | --- |
| `uvicorn[standard]` | ASGI server |
| `psycopg[binary]` | PostgreSQL drayveri |
| `PyJWT` | JWT token yaratish va tekshirish |
| `pwdlib[argon2]` yoki `passlib[bcrypt]` | Parolni hash qilish |
| `httpx` | Telegram'ga xabar yuborish va testlarda API chaqirish |
| `pytest` | Testlar |
| `ruff` | Linter va formatlash |

### Sync yoki async?

MVP uchun **sync SQLAlchemy** (`Session`, oddiy `def` endpointlar) tavsiya etiladi — o‘rganish osonroq, xatolar kamroq. Agar async'ni yaxshi tushunsangiz, `AsyncSession` + `asyncpg` ishlatishingiz mumkin, lekin butun loyihada **bitta** yondashuvni tanlang va aralashtirmang.

### Bonus (majburiy emas)

- Docker + docker-compose
- APScheduler / Celery / arq (eslatmalar uchun)
- GitHub Actions (testlarni avtomatik ishga tushirish)

---

## 5. Django'dan FastAPI'ga — nima nimaga mos keladi

Evently'da ishlatgan narsalaringizning FastAPI'dagi muqobili:

| Django / DRF (Evently) | FastAPI (NavbatGo) |
| --- | --- |
| `models.py` (Django ORM) | SQLAlchemy modellari (`app/models/`) |
| `makemigrations` / `migrate` | `alembic revision --autogenerate` / `alembic upgrade head` |
| Serializer | Pydantic sxemasi (`app/schemas/`) — kirish va chiqish uchun alohida |
| `ViewSet` / `APIView` | `APIRouter` + funksiyalar |
| `permission_classes` | `Depends(get_current_user)`, `Depends(require_role(...))` |
| `request.user` | `current_user: User = Depends(get_current_user)` |
| `simplejwt` | O‘zingiz yozasiz: `PyJWT` + parol hash |
| `drf-spectacular` | Tayyor: `/docs` va `/openapi.json` |
| `transaction.atomic()` | `with session.begin():` yoki `session.commit()` / `rollback()` |
| `select_for_update()` | `select(...).with_for_update()` |
| `UniqueConstraint` | `UniqueConstraint` / `Index(..., unique=True, postgresql_where=...)` |
| `transaction.on_commit` | `BackgroundTasks` (javob qaytgandan keyin ishlaydi) |
| Management command | Oddiy Python skript: `python -m app.jobs.send_reminders` |
| Django Admin | Yo‘q — barcha boshqaruv API orqali |
| `django.test.TestCase` | `pytest` + `TestClient` + test bazasi |

---

## 6. Rollar va funksiyalar

Tizimda ikkita rol bor: **Xizmat ko‘rsatuvchi (`provider`)** va **Mijoz (`client`)**. Rol ro‘yxatdan o‘tishda tanlanadi va keyin o‘zgartirilmaydi.

### 6.1. Xizmat ko‘rsatuvchi (`provider`)

| # | Funksiya | Izoh |
| --- | --- | --- |
| P1 | Profil yaratish | Biznes nomi, kategoriya, manzil, telefon, tavsif |
| P2 | Xizmat turlarini kiritish | Masalan: "Soch olish", "Soqol olish", "Noutbuk tozalash" |
| P3 | Xizmat narxini belgilash | Har bir xizmatning narxi va davomiyligi |
| P4 | Ish vaqtlarini kiritish | Haftaning har bir kuni uchun boshlanish/tugash vaqti yoki dam olish kuni |
| P5 | Bo‘sh vaqt slotlarini yaratish | Ish vaqti asosida avtomatik generatsiya va qo‘lda qo‘shish |
| P6 | Navbatlarni ko‘rish | Sana va status bo‘yicha filter |
| P7 | Navbatni tasdiqlash | `pending` → `confirmed` |
| P8 | Navbatni bekor qilish | Sabab ko‘rsatiladi |
| P9 | Slotni bloklash | Masalan, shaxsiy ish uchun vaqtni yopib qo‘yish |
| P10 | Telegram hisobini bog‘lash | Xabarnomalar olish uchun |

### 6.2. Mijoz (`client`)

| # | Funksiya | Izoh |
| --- | --- | --- |
| C1 | Xizmat ko‘rsatuvchilar ro‘yxatini ko‘rish | Kategoriya bo‘yicha filter, qidiruv |
| C2 | Xizmat turini tanlash | Xizmat ko‘rsatuvchining faol xizmatlari |
| C3 | Bo‘sh vaqtlarni ko‘rish | Faqat bo‘sh va kelajakdagi slotlar |
| C4 | Navbat band qilish | Xizmat + slot tanlanadi |
| C5 | Navbatni bekor qilish | Faqat o‘z navbatini |
| C6 | O‘z navbatlari tarixini ko‘rish | Barcha statuslar, shu jumladan bekor qilinganlar |
| C7 | Telegram hisobini bog‘lash | Xabarnomalar olish uchun |

### 6.3. Telegram bot

| # | Xabarnoma | Kimga |
| --- | --- | --- |
| T1 | Yangi navbat band qilindi (tasdiq kutilmoqda) | Xizmat ko‘rsatuvchiga |
| T2 | Navbat tasdiqlandi | Mijozga |
| T3 | Navbat bekor qilindi | Qarshi tomonga (mijoz bekor qilsa — ustaga, usta bekor qilsa — mijozga) |
| T4 | Uchrashuvdan oldin eslatma | Mijozga (va ustaga — ixtiyoriy) |

> **Eslatma:** Ro‘yxatdan o‘tishda faqat `client` yoki `provider` rolini tanlash mumkin. Boshqa qiymat (masalan, `admin`) yuborilsa — `422` qaytadi.

---

## 7. Asosiy tushunchalar: ish vaqti, slot, navbat

Bu loyihaning eng muhim qismi — vaqt bilan ishlash. Kod yozishdan oldin quyidagilarni yaxshilab tushunib oling.

### 7.1. Ish vaqti (WorkingHours)

Usta haftaning har bir kuni uchun ish vaqtini kiritadi:

| Kun | Ish vaqti |
| --- | --- |
| Dushanba | 09:00 – 18:00 |
| Seshanba | 09:00 – 18:00 |
| ... | ... |
| Shanba | 10:00 – 15:00 |
| Yakshanba | Dam olish kuni |

Ish vaqtining o‘zi navbat emas — u faqat **shablon**.

### 7.2. Slot (TimeSlot)

Slot — aniq bir sanadagi aniq vaqt oralig‘i. Masalan: **2026-12-07, 10:00 – 10:30**.

Usta "keyingi 7 kun uchun 30 daqiqalik slotlar yarat" desa, tizim ish vaqtiga qarab slotlarni yaratadi:

```
Dushanba, 2026-12-07 (ish vaqti 09:00–18:00, slot = 30 daq.)
09:00–09:30  09:30–10:00  10:00–10:30  ...  17:30–18:00   → 18 ta slot
```

Slot holatlari:

| Status | Ma’nosi |
| --- | --- |
| `available` | Bo‘sh, mijoz band qilishi mumkin |
| `booked` | Faol navbat (`pending` yoki `confirmed`) bor |
| `blocked` | Usta qo‘lda yopib qo‘ygan |

### 7.3. Navbat (Appointment)

Navbat — mijoz + xizmat + slot. Masalan: *"Aziz Karimov, Soch olish, 2026-12-07 10:00–10:30, 80 000 so‘m"*.

### 7.4. Slot generatsiyasi algoritmi

```
Kirish: date_from, date_to, slot_minutes
│
├── date_to - date_from 30 kundan oshmasin
├── slot_minutes 15 dan 240 gacha bo‘lsin
│
└── Har bir sana uchun (date_from ... date_to):
    ├── Shu hafta kuni uchun ish vaqti yo‘q yoki dam olish kuni → o‘tkazib yuborish
    └── current = start_time
        while current + slot_minutes <= end_time:
            ├── Slot o‘tmishda bo‘lsa → o‘tkazib yuborish
            ├── Shu vaqtga mavjud slot bilan kesishsa → o‘tkazib yuborish
            ├── Yangi slot yaratish (status = available)
            └── current += slot_minutes

Natija: { "created": 54, "skipped": 6 }
```

> Generatsiyani bir necha marta chaqirish **takroriy slotlar** yaratmasligi kerak (idempotent bo‘lishi kerak).

---

## 8. Majburiy biznes qoidalari

Bu qoidalar — loyihaning yuragi. Ularning har biri **backend'da** tekshirilishi va **test bilan** qoplanishi kerak.

### 8.1. Asosiy qoidalar (topshiriqda berilgan)

| # | Qoida | Qanday tekshiriladi |
| --- | --- | --- |
| **BR-1** | Bir vaqt oralig‘ini (slotni) **ikki mijoz band qila olmaydi** | Partial unique index + `SELECT ... FOR UPDATE` |
| **BR-2** | Xizmat ko‘rsatuvchi **faqat o‘z** navbatlari, xizmatlari va slotlarini boshqaradi | Har bir so‘rovda `provider_id == current_provider.id` tekshiruvi |
| **BR-3** | Mijoz **faqat o‘z** navbatini ko‘radi va bekor qiladi | `client_id == current_user.id` |
| **BR-4** | Band qilingan vaqt **boshqa mijozga ko‘rinmaydi** | Ochiq slotlar ro‘yxatida faqat `status = available` |
| **BR-5** | Bekor qilingan navbat **o‘chirilmaydi**, tarixda saqlanadi | `status = cancelled`, `cancelled_at`, `cancelled_by`, `cancel_reason` |

### 8.2. Qo‘shimcha qoidalar (loyiha to‘g‘ri ishlashi uchun zarur)

| # | Qoida |
| --- | --- |
| **BR-6** | O‘tgan yoki boshlanib ketgan slotni band qilib bo‘lmaydi. |
| **BR-7** | Xizmat va slot **bitta xizmat ko‘rsatuvchiga** tegishli bo‘lishi kerak. |
| **BR-8** | Xizmat davomiyligi slot davomiyligidan oshmasligi kerak. |
| **BR-9** | Faqat `is_active = true` bo‘lgan xizmatni band qilish mumkin. |
| **BR-10** | Navbat bekor qilinsa va slot hali kelajakda bo‘lsa, slot yana `available` bo‘ladi. |
| **BR-11** | Navbat statusi faqat **ruxsat etilgan tartibda** o‘zgaradi (9-bo‘limga qarang). |
| **BR-12** | Navbat yaratilganda xizmat **nomi va narxi** navbatga nusxalanadi (keyin narx o‘zgarsa ham tarix buzilmaydi). |
| **BR-13** | Bir provider'ning slotlari bir-biri bilan **kesishmasligi** kerak. |
| **BR-14** | `booked` slotni o‘chirib yoki bloklab bo‘lmaydi — avval navbatni bekor qilish kerak. |
| **BR-15** | Navbati bor xizmatni o‘chirib bo‘lmaydi — faqat `is_active = false` qilinadi. |
| **BR-16** | Ish vaqtida `end_time > start_time` bo‘lishi kerak; bir kun uchun bitta yozuv. |
| **BR-17** | Profil yaratmagan provider xizmat, ish vaqti va slot qo‘sha olmaydi. |

### 8.3. Navbat band qilish algoritmi

```
Mijoz POST /api/v1/appointments { service_id, time_slot_id, note } yuboradi
│
├── Foydalanuvchi client'mi?                             yo‘q → 403
├── Xizmat mavjud va faolmi?                              yo‘q → 404 / 400 service_inactive
├── Slotni QULFLAB olish (SELECT ... FOR UPDATE)          topilmadi → 404
├── Slot va xizmat bitta provider'nikimi?                 yo‘q → 400 slot_service_mismatch
├── Slot kelajakdami?                                     yo‘q → 400 slot_in_past
├── Slot statusi available'mi?                            yo‘q → 409 slot_not_available
├── Xizmat davomiyligi slotga sig‘adimi?                  yo‘q → 400 service_too_long
│
└── Hammasi joyida:
    ├── Appointment yaratish (status = pending, narx va nom nusxalanadi)
    ├── Slot.status = booked
    ├── COMMIT
    ├── 201 Created
    └── Background task: provider'ga Telegram xabar (T1)
```

---

## 9. Navbat holatlari (status lifecycle)

```mermaid
stateDiagram-v2
    [*] --> pending: Mijoz band qildi
    pending --> confirmed: Provider tasdiqladi
    pending --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> cancelled: Mijoz yoki provider bekor qildi
    confirmed --> completed: Provider "bajarildi" deb belgiladi (bonus)
    cancelled --> [*]
    completed --> [*]
```

| Hozirgi status | Yangi status | Kim qila oladi | Shart |
| --- | --- | --- | --- |
| `pending` | `confirmed` | Provider | Uchrashuv hali boshlanmagan |
| `pending` | `cancelled` | Mijoz yoki provider | Uchrashuv hali boshlanmagan |
| `confirmed` | `cancelled` | Mijoz yoki provider | Uchrashuv hali boshlanmagan |
| `confirmed` | `completed` | Provider | Uchrashuv vaqti boshlangan *(bonus)* |
| `cancelled` | — | Hech kim | Yakuniy holat |
| `completed` | — | Hech kim | Yakuniy holat |

Ruxsat etilmagan har qanday o‘tish → `409 Conflict`, `code = invalid_status_transition`.

> **Maslahat:** O‘tishlarni `if/elif` bilan har joyda tekshirmang. Bitta lug‘at yozing va hamma joyda shundan foydalaning:
>
> ```python
> ALLOWED_TRANSITIONS = {
>     AppointmentStatus.PENDING: {AppointmentStatus.CONFIRMED, AppointmentStatus.CANCELLED},
>     AppointmentStatus.CONFIRMED: {AppointmentStatus.CANCELLED, AppointmentStatus.COMPLETED},
>     AppointmentStatus.CANCELLED: set(),
>     AppointmentStatus.COMPLETED: set(),
> }
> ```

---

## 10. Database dizayni

Topshiriqda berilgan 5 ta model: **`User`**, **`ServiceProvider`**, **`Service`**, **`TimeSlot`**, **`Appointment`**.
"Ish vaqtlarini kiritish" funksiyasi uchun 6-model — **`WorkingHours`** — qo‘shiladi.

### 10.1. ER diagramma

```mermaid
erDiagram
    USER ||--o| SERVICE_PROVIDER : "provider profili"
    USER ||--o{ APPOINTMENT : "mijoz sifatida"
    SERVICE_PROVIDER ||--o{ SERVICE : "xizmatlari"
    SERVICE_PROVIDER ||--o{ WORKING_HOURS : "ish vaqti"
    SERVICE_PROVIDER ||--o{ TIME_SLOT : "slotlari"
    SERVICE_PROVIDER ||--o{ APPOINTMENT : "navbatlari"
    SERVICE ||--o{ APPOINTMENT : "qaysi xizmat"
    TIME_SLOT ||--o{ APPOINTMENT : "qaysi vaqt (tarix bilan)"

    USER {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string phone_number
        string role "client | provider"
        bool is_active
        bigint telegram_chat_id UK "null"
        string telegram_link_token UK "null"
        datetime created_at
    }

    SERVICE_PROVIDER {
        int id PK
        int user_id FK, UK
        string business_name
        string category "barbershop | repair | tutor | other"
        text description
        string address
        string phone_number
        bool is_active
        datetime created_at
    }

    SERVICE {
        int id PK
        int provider_id FK
        string name
        text description
        int price "so'mda"
        int duration_minutes
        bool is_active
        datetime created_at
    }

    WORKING_HOURS {
        int id PK
        int provider_id FK
        int weekday "0=Dushanba ... 6=Yakshanba"
        time start_time "null"
        time end_time "null"
        bool is_day_off
    }

    TIME_SLOT {
        int id PK
        int provider_id FK
        datetime start_at
        datetime end_at
        string status "available | booked | blocked"
        datetime created_at
    }

    APPOINTMENT {
        int id PK
        int client_id FK
        int provider_id FK
        int service_id FK
        int time_slot_id FK
        string service_name "nusxa"
        int price "nusxa"
        string status "pending | confirmed | cancelled | completed"
        text note "null"
        string cancelled_by "client | provider | null"
        text cancel_reason "null"
        bool reminder_sent
        datetime created_at
        datetime confirmed_at "null"
        datetime cancelled_at "null"
    }
```

### 10.2. `User`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `email` | `String(255)`, unique | Login uchun |
| `hashed_password` | `String` | **Hech qachon** ochiq parol saqlanmaydi |
| `full_name` | `String(150)` | |
| `phone_number` | `String(20)` | `+998XXXXXXXXX` |
| `role` | `Enum("client", "provider")` | Ro‘yxatdan o‘tishda tanlanadi |
| `is_active` | `Boolean`, default `true` | |
| `telegram_chat_id` | `BigInteger`, unique, nullable | |
| `telegram_link_token` | `String`, unique, nullable | Botni bog‘lash uchun vaqtinchalik token |
| `created_at` | `DateTime(timezone=True)` | |

### 10.3. `ServiceProvider`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `user_id` | `FK → users.id`, **unique** | Bitta user — bitta profil (one-to-one) |
| `business_name` | `String(150)` | "Barber Aziz", "PC Doctor" |
| `category` | `Enum` | `barbershop`, `repair`, `tutor`, `other` |
| `description` | `Text` | |
| `address` | `String(255)` | |
| `phone_number` | `String(20)` | Biznes telefoni |
| `is_active` | `Boolean` | Faol bo‘lmagan provider ro‘yxatda ko‘rinmaydi |

### 10.4. `Service`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `provider_id` | `FK → service_providers.id` | |
| `name` | `String(150)` | |
| `description` | `Text`, nullable | |
| `price` | `Integer` | So‘mda, `>= 0` (`CheckConstraint`) |
| `duration_minutes` | `Integer` | 5 dan 480 gacha |
| `is_active` | `Boolean` | O‘chirish o‘rniga `false` qilinadi |

### 10.5. `WorkingHours`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `provider_id` | `FK` | |
| `weekday` | `SmallInteger` | `0` — Dushanba, `6` — Yakshanba |
| `start_time`, `end_time` | `Time`, nullable | Dam olish kunida `null` |
| `is_day_off` | `Boolean` | |

Constraint: `UniqueConstraint("provider_id", "weekday")`.

### 10.6. `TimeSlot`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `provider_id` | `FK` | |
| `start_at`, `end_at` | `DateTime(timezone=True)` | `end_at > start_at` (`CheckConstraint`) |
| `status` | `Enum` | `available`, `booked`, `blocked` |

Constraint: `UniqueConstraint("provider_id", "start_at")`. Kesishishni esa service qatlamida tekshiring.
Index: `(provider_id, start_at)` — slotlarni sana bo‘yicha tez qidirish uchun.

### 10.7. `Appointment`

| Maydon | Turi | Izoh |
| --- | --- | --- |
| `client_id` | `FK → users.id` | |
| `provider_id` | `FK → service_providers.id` | Qidiruvni tezlashtirish uchun saqlanadi |
| `service_id` | `FK → services.id` | |
| `time_slot_id` | `FK → time_slots.id` | |
| `service_name` | `String` | Band qilish paytidagi nom — **nusxa** |
| `price` | `Integer` | Band qilish paytidagi narx — **nusxa** |
| `status` | `Enum` | `pending`, `confirmed`, `cancelled`, `completed` |
| `note` | `Text`, nullable | Mijozning izohi ("Noutbuk yonmayapti") |
| `cancelled_by` | `Enum("client", "provider")`, nullable | |
| `cancel_reason` | `Text`, nullable | |
| `reminder_sent` | `Boolean`, default `false` | Eslatma ikki marta ketmasligi uchun |
| `created_at`, `confirmed_at`, `cancelled_at` | `DateTime(timezone=True)` | |

**Eng muhim constraint — BR-1 ning DB darajasidagi kafolati:**

```python
__table_args__ = (
    Index(
        "uq_active_appointment_per_slot",
        "time_slot_id",
        unique=True,
        postgresql_where=text("status IN ('pending', 'confirmed')"),
    ),
)
```

> **Nega oddiy `unique=True` emas?** Chunki bitta slotda bir nechta **bekor qilingan** navbat bo‘lishi mumkin (tarix — BR-5), lekin **faol** navbat faqat bitta bo‘lishi kerak. Partial index aynan shuni ta’minlaydi.

---

## 11. API endpointlar

Barcha endpointlar `/api/v1/` prefiksi bilan boshlanadi. Router'larni **tag**'lar bilan guruhlang — Swagger'da tartibli ko‘rinadi.

### 11.1. Auth — `tags=["Auth"]`

| Method | Endpoint | Kim uchun | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/auth/register` | Hamma | Ro‘yxatdan o‘tish (`role`: `client` yoki `provider`) |
| `POST` | `/auth/login` | Hamma | Email + parol → `access_token`, `refresh_token` |
| `POST` | `/auth/refresh` | Hamma | Yangi `access_token` |
| `GET` | `/auth/me` | Login qilgan | O‘z profili |
| `PATCH` | `/auth/me` | Login qilgan | Ism, telefonni tahrirlash (`role` va `email` — yo‘q) |

> **Swagger'dagi "Authorize" tugmasi** ishlashi uchun `OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")` ishlating va login endpointi `OAuth2PasswordRequestForm` (form-data, `username` maydoniga email yoziladi) qabul qilsin.

### 11.2. Provider kabineti — `tags=["Provider"]` (faqat `provider`)

| Method | Endpoint | Tavsif |
| --- | --- | --- |
| `POST` | `/provider/profile` | Profil yaratish |
| `GET` | `/provider/profile` | O‘z profili |
| `PATCH` | `/provider/profile` | Profilni tahrirlash |
| `GET` | `/provider/services` | O‘z xizmatlari (faol va nofaol) |
| `POST` | `/provider/services` | Xizmat qo‘shish |
| `PATCH` | `/provider/services/{service_id}` | Xizmatni tahrirlash (narx, davomiylik, `is_active`) |
| `DELETE` | `/provider/services/{service_id}` | O‘chirish (navbati bo‘lsa — `409`, BR-15) |
| `GET` | `/provider/working-hours` | Haftalik ish vaqti |
| `PUT` | `/provider/working-hours` | Butun haftani bir so‘rovda saqlash |
| `GET` | `/provider/slots` | O‘z slotlari (`?date_from=&date_to=&status=`) |
| `POST` | `/provider/slots` | Bitta slotni qo‘lda yaratish |
| `POST` | `/provider/slots/generate` | Ish vaqti asosida slotlar generatsiyasi |
| `PATCH` | `/provider/slots/{slot_id}` | Bloklash / blokdan chiqarish |
| `DELETE` | `/provider/slots/{slot_id}` | Slotni o‘chirish (`booked` bo‘lsa — `409`) |
| `GET` | `/provider/appointments` | O‘z navbatlari (`?status=&date=`) |
| `POST` | `/provider/appointments/{id}/confirm` | Tasdiqlash |
| `POST` | `/provider/appointments/{id}/cancel` | Bekor qilish (`reason` majburiy) |

### 11.3. Katalog (ochiq) — `tags=["Catalog"]`

| Method | Endpoint | Kim uchun | Tavsif |
| --- | --- | --- | --- |
| `GET` | `/providers` | Hamma | Faol provider'lar (`?category=&search=&page=&size=`) |
| `GET` | `/providers/{provider_id}` | Hamma | Provider haqida batafsil |
| `GET` | `/providers/{provider_id}/services` | Hamma | Faqat faol xizmatlar |
| `GET` | `/providers/{provider_id}/slots` | Hamma | Faqat **bo‘sh va kelajakdagi** slotlar (`?date=2026-12-07&service_id=3`) |

`service_id` berilsa — faqat shu xizmat sig‘adigan slotlar qaytariladi (BR-8).

### 11.4. Navbatlar (mijoz) — `tags=["Appointments"]` (faqat `client`)

| Method | Endpoint | Tavsif |
| --- | --- | --- |
| `POST` | `/appointments` | Navbat band qilish |
| `GET` | `/appointments/my` | O‘z navbatlari tarixi (`?status=&page=`) |
| `GET` | `/appointments/{id}` | Bitta navbat (faqat o‘ziniki, aks holda `404`) |
| `POST` | `/appointments/{id}/cancel` | Bekor qilish (`reason` ixtiyoriy) |

### 11.5. Telegram — `tags=["Telegram"]`

| Method | Endpoint | Kim uchun | Tavsif |
| --- | --- | --- | --- |
| `POST` | `/telegram/link` | Login qilgan | Botni bog‘lash havolasi |
| `POST` | `/telegram/confirm` | Faqat bot (`X-Bot-Secret`) | Hisobni bog‘lash |

### 11.6. Xizmat endpointlari

| Endpoint | Tavsif |
| --- | --- |
| `/docs` | Swagger UI |
| `/redoc` | ReDoc |
| `/openapi.json` | OpenAPI schema |
| `/health` | `{"status": "ok"}` — deploy uchun tekshiruv |

### 11.7. Pagination formati

Barcha ro‘yxatlar bir xil formatda qaytsin:

```json
{
  "items": [],
  "total": 42,
  "page": 1,
  "size": 20,
  "pages": 3
}
```

Buning uchun umumiy `Page[T]` generic Pydantic sxemasini yozing.

---

## 12. Request / Response namunalari

### 12.1. Ro‘yxatdan o‘tish

**Request** — `POST /api/v1/auth/register`

```json
{
  "email": "aziz@example.com",
  "password": "StrongPass123!",
  "full_name": "Aziz Karimov",
  "phone_number": "+998901234567",
  "role": "client"
}
```

**Response** — `201 Created`

```json
{
  "id": 7,
  "email": "aziz@example.com",
  "full_name": "Aziz Karimov",
  "phone_number": "+998901234567",
  "role": "client",
  "telegram_linked": false,
  "created_at": "2026-12-01T10:15:00+05:00"
}
```

> Kirish (`UserCreate`) va chiqish (`UserRead`) uchun **alohida** sxema ishlating. `UserRead` da `password` va `hashed_password` bo‘lmasligi shart — `response_model` bunga kafolat beradi.

### 12.2. Login

**Request** — `POST /api/v1/auth/login` (`application/x-www-form-urlencoded`)

```
username=aziz@example.com&password=StrongPass123!
```

**Response** — `200 OK`

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 12.3. Provider profili

**Request** — `POST /api/v1/provider/profile`

```json
{
  "business_name": "Barber Aziz",
  "category": "barbershop",
  "description": "Erkaklar sartaroshxonasi. 10 yillik tajriba.",
  "address": "Toshkent, Chilonzor 9-kvartal, 12-uy",
  "phone_number": "+998901112233"
}
```

### 12.4. Xizmat qo‘shish

**Request** — `POST /api/v1/provider/services`

```json
{
  "name": "Soch olish",
  "description": "Klassik yoki zamonaviy soch turmagi",
  "price": 80000,
  "duration_minutes": 30
}
```

### 12.5. Ish vaqtini saqlash

**Request** — `PUT /api/v1/provider/working-hours`

```json
{
  "days": [
    { "weekday": 0, "start_time": "09:00", "end_time": "18:00", "is_day_off": false },
    { "weekday": 1, "start_time": "09:00", "end_time": "18:00", "is_day_off": false },
    { "weekday": 2, "start_time": "09:00", "end_time": "18:00", "is_day_off": false },
    { "weekday": 3, "start_time": "09:00", "end_time": "18:00", "is_day_off": false },
    { "weekday": 4, "start_time": "09:00", "end_time": "18:00", "is_day_off": false },
    { "weekday": 5, "start_time": "10:00", "end_time": "15:00", "is_day_off": false },
    { "weekday": 6, "start_time": null, "end_time": null, "is_day_off": true }
  ]
}
```

### 12.6. Slotlar generatsiyasi

**Request** — `POST /api/v1/provider/slots/generate`

```json
{
  "date_from": "2026-12-07",
  "date_to": "2026-12-13",
  "slot_minutes": 30
}
```

**Response** — `201 Created`

```json
{
  "created": 100,
  "skipped": 0
}
```

### 12.7. Bo‘sh slotlarni ko‘rish (mijoz)

**Request** — `GET /api/v1/providers/3/slots?date=2026-12-07&service_id=5`

**Response** — `200 OK`

```json
[
  { "id": 101, "start_at": "2026-12-07T09:00:00+05:00", "end_at": "2026-12-07T09:30:00+05:00" },
  { "id": 102, "start_at": "2026-12-07T09:30:00+05:00", "end_at": "2026-12-07T10:00:00+05:00" },
  { "id": 104, "start_at": "2026-12-07T10:30:00+05:00", "end_at": "2026-12-07T11:00:00+05:00" }
]
```

> 103-slot ro‘yxatda yo‘q — u allaqachon band qilingan (BR-4).

### 12.8. Navbat band qilish

**Request** — `POST /api/v1/appointments`

```json
{
  "service_id": 5,
  "time_slot_id": 104,
  "note": "Soqolni ham to‘g‘rilab bersangiz"
}
```

**Response** — `201 Created`

```json
{
  "id": 58,
  "status": "pending",
  "service_name": "Soch olish",
  "price": 80000,
  "note": "Soqolni ham to‘g‘rilab bersangiz",
  "start_at": "2026-12-07T10:30:00+05:00",
  "end_at": "2026-12-07T11:00:00+05:00",
  "provider": {
    "id": 3,
    "business_name": "Barber Aziz",
    "address": "Toshkent, Chilonzor 9-kvartal, 12-uy",
    "phone_number": "+998901112233"
  },
  "created_at": "2026-12-01T12:40:00+05:00"
}
```

**Xato holat** — `409 Conflict`

```json
{
  "detail": "Bu vaqt allaqachon band qilingan.",
  "code": "slot_not_available"
}
```

### 12.9. Navbatni bekor qilish (provider)

**Request** — `POST /api/v1/provider/appointments/58/cancel`

```json
{
  "reason": "Kasal bo‘lib qoldim, boshqa kunga yoziling."
}
```

**Response** — `200 OK`

```json
{
  "id": 58,
  "status": "cancelled",
  "cancelled_by": "provider",
  "cancel_reason": "Kasal bo‘lib qoldim, boshqa kunga yoziling.",
  "cancelled_at": "2026-12-06T18:05:00+05:00"
}
```

---

## 13. Validation va xatolar

### 13.1. HTTP status kodlari

| Kod | Qachon |
| --- | --- |
| `200 OK` | Muvaffaqiyatli o‘qish / yangilash / amal |
| `201 Created` | Yangi obyekt yaratildi |
| `204 No Content` | Muvaffaqiyatli o‘chirildi |
| `400 Bad Request` | Biznes qoida buzildi |
| `401 Unauthorized` | Token yo‘q, yaroqsiz yoki muddati o‘tgan |
| `403 Forbidden` | Rol mos emas (masalan, client provider endpointini chaqirdi) |
| `404 Not Found` | Obyekt topilmadi **yoki foydalanuvchiga tegishli emas** |
| `409 Conflict` | Holat bilan to‘qnashuv: slot band, noto‘g‘ri status o‘tishi |
| `422 Unprocessable Entity` | Pydantic validation xatosi (FastAPI standarti) |

> **Nega boshqaning navbati uchun `403` emas, `404`?** `403` qaytarsangiz, "bunday ID li navbat bor, lekin sizniki emas" degan ma’lumotni oshkor qilasiz. Begona resursga `404` qaytarish xavfsizroq.

### 13.2. Biznes xatolar uchun yagona format

O‘zingizning exception klassingizni yozing va global handler orqali yagona formatda qaytaring:

```python
class BusinessError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )
```

| `code` | Status | `detail` (misol) |
| --- | --- | --- |
| `slot_not_available` | 409 | Bu vaqt allaqachon band qilingan. |
| `slot_in_past` | 400 | O‘tgan vaqtni band qilib bo‘lmaydi. |
| `slot_service_mismatch` | 400 | Xizmat va vaqt bitta ustaga tegishli emas. |
| `service_too_long` | 400 | Xizmat davomiyligi tanlangan vaqtga sig‘maydi. |
| `service_inactive` | 400 | Bu xizmat hozir mavjud emas. |
| `invalid_status_transition` | 409 | Navbatni bu holatga o‘tkazib bo‘lmaydi. |
| `appointment_started` | 400 | Boshlangan uchrashuvni bekor qilib bo‘lmaydi. |
| `slot_overlap` | 409 | Bu vaqt mavjud slot bilan kesishadi. |
| `slot_booked` | 409 | Band qilingan slotni o‘zgartirib bo‘lmaydi. |
| `service_has_appointments` | 409 | Navbati bor xizmatni o‘chirib bo‘lmaydi. Uni nofaol qiling. |
| `profile_required` | 400 | Avval provider profilini yarating. |
| `profile_exists` | 409 | Profil allaqachon mavjud. |

### 13.3. Validation qoidalari ro‘yxati

**User:**

- `email` — `EmailStr`, unikal.
- `password` — kamida 8 belgi, kamida bitta harf va bitta raqam.
- `phone_number` — `^\+998\d{9}$`.
- `role` — faqat `client` yoki `provider`.

**ServiceProvider:**

- `business_name` — 2–150 belgi.
- `category` — enum qiymatlaridan biri.

**Service:**

- `name` — 2–150 belgi.
- `price` — `>= 0`.
- `duration_minutes` — 5–480.

**WorkingHours:**

- 7 ta kun, har bir `weekday` faqat bir marta.
- `is_day_off = false` bo‘lsa — `start_time` va `end_time` majburiy, `end_time > start_time`.

**TimeSlot / generatsiya:**

- `end_at > start_at`, `start_at` kelajakda.
- `date_to >= date_from`, oraliq ≤ 30 kun.
- `slot_minutes` — 15–240.

**Appointment:**

- `note` — maksimal 500 belgi.
- Provider bekor qilganda `reason` — majburiy, 3–500 belgi.

---

## 14. Ruxsatlar (role-based access)

### 14.1. Ruxsatlar jadvali

| Amal | Mehmon | Client | Provider |
| --- | :---: | :---: | :---: |
| Ro‘yxatdan o‘tish / login | ✅ | — | — |
| Provider'lar, xizmatlar, bo‘sh slotlarni ko‘rish | ✅ | ✅ | ✅ |
| Navbat band qilish | ❌ 401 | ✅ | ❌ 403 |
| O‘z navbatlarini ko‘rish / bekor qilish | ❌ 401 | ✅ (faqat o‘ziniki) | ❌ 403 |
| Profil, xizmat, ish vaqti, slotlarni boshqarish | ❌ 401 | ❌ 403 | ✅ (faqat o‘ziniki) |
| Navbatni tasdiqlash / bekor qilish | ❌ 401 | ❌ 403 | ✅ (faqat o‘ziniki) |
| Telegram bog‘lash | ❌ 401 | ✅ | ✅ |

### 14.2. Dependency'lar orqali amalga oshirish

```python
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Tokenni tekshiradi va foydalanuvchini qaytaradi. Aks holda 401."""


def require_role(*roles: UserRole):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Bu amal uchun ruxsat yo‘q.")
        return user
    return checker


def get_current_provider(
    user: User = Depends(require_role(UserRole.PROVIDER)),
    db: Session = Depends(get_db),
) -> ServiceProvider:
    """Provider profilini qaytaradi. Profil bo‘lmasa — 400 profile_required."""
```

Endpoint'da:

```python
@router.post("/provider/appointments/{appointment_id}/confirm")
def confirm_appointment(
    appointment_id: int,
    provider: ServiceProvider = Depends(get_current_provider),
    db: Session = Depends(get_db),
):
    ...
```

### 14.3. "Faqat o‘ziniki" qoidasi (BR-2, BR-3)

Obyektni **avval olib, keyin tekshirmang** — so‘rovning o‘zida egasi bo‘yicha filtrlang:

```python
# ❌ Yomon: begona navbat ham olinadi, keyin tekshiruv unutilishi mumkin
appointment = db.get(Appointment, appointment_id)

# ✅ Yaxshi: begona navbat umuman topilmaydi → 404
appointment = db.scalar(
    select(Appointment).where(
        Appointment.id == appointment_id,
        Appointment.provider_id == provider.id,
    )
)
```

---

## 15. Telegram bot

### 15.1. Umumiy arxitektura

```mermaid
flowchart LR
    U[Foydalanuvchi] -- "1. POST /telegram/link" --> API[FastAPI]
    API -- "2. t.me/NavbatGoBot?start=TOKEN" --> U
    U -- "3. /start TOKEN" --> BOT[aiogram bot]
    BOT -- "4. POST /telegram/confirm + X-Bot-Secret" --> API
    API -- "5. telegram_chat_id saqlanadi" --> DB[(PostgreSQL)]
    API -- "6. Xabarnomalar (BackgroundTasks + httpx)" --> TG[Telegram Bot API]
    CRON[cron: send_reminders] -- "7. Eslatmalar" --> TG
```

- **Bot** (`bot/` papkasi, aiogram) — alohida jarayon. Bazaga to‘g‘ridan-to‘g‘ri ulanmaydi, faqat backend API orqali ishlaydi.
- **FastAPI** — xabarnomalarni Telegram Bot API (`sendMessage`) orqali `httpx` bilan yuboradi.
- **Eslatmalar** — cron orqali ishga tushadigan alohida skript.

### 15.2. Telegram hisobini bog‘lash

1. Foydalanuvchi `POST /api/v1/telegram/link` yuboradi.
2. Backend tasodifiy token yaratadi (`secrets.token_urlsafe(16)`), saqlaydi va havola qaytaradi:
   ```json
   { "link": "https://t.me/NavbatGoBot?start=Xk3pQ9vT2mLw8aR1" }
   ```
3. Foydalanuvchi havolani ochadi → bot `/start Xk3pQ9vT2mLw8aR1` oladi.
4. Bot backend'ga yuboradi:
   ```http
   POST /api/v1/telegram/confirm
   X-Bot-Secret: <BOT_API_SECRET>

   { "token": "Xk3pQ9vT2mLw8aR1", "chat_id": 123456789 }
   ```
5. Backend `telegram_chat_id` ni saqlaydi va tokenni o‘chiradi.
6. Bot javob beradi: *"✅ Hisobingiz bog‘landi! Endi navbatlaringiz haqida xabar olasiz."*

### 15.3. Xabarnomalar

**T1 — Yangi navbat (provider'ga):**

```
🆕 Yangi navbat — tasdiqlash kutilmoqda

👤 Aziz Karimov (+998901234567)
✂️ Soch olish — 80 000 so‘m
🗓 7-dekabr, 10:30–11:00
📝 "Soqolni ham to‘g‘rilab bersangiz"
```

**T2 — Navbat tasdiqlandi (mijozga):**

```
✅ Navbatingiz tasdiqlandi!

🏪 Barber Aziz
✂️ Soch olish — 80 000 so‘m
🗓 7-dekabr, 10:30
📍 Toshkent, Chilonzor 9-kvartal, 12-uy
📞 +998901112233
```

**T3 — Navbat bekor qilindi (qarshi tomonga):**

```
❌ Navbat bekor qilindi

🏪 Barber Aziz
🗓 7-dekabr, 10:30
💬 Sabab: Kasal bo‘lib qoldim, boshqa kunga yoziling.
```

**T4 — Eslatma (mijozga, uchrashuvdan `REMINDER_MINUTES_BEFORE` daqiqa oldin, default — 120):**

```
⏰ Eslatma!

2 soatdan keyin uchrashuvingiz bor:
🏪 Barber Aziz
✂️ Soch olish
🗓 Bugun, 10:30
📍 Toshkent, Chilonzor 9-kvartal, 12-uy
```

### 15.4. Xabarnomani yuborish — `BackgroundTasks`

```python
@router.post("/appointments", status_code=201)
def create_appointment(
    data: AppointmentCreate,
    background_tasks: BackgroundTasks,
    client: User = Depends(require_role(UserRole.CLIENT)),
    db: Session = Depends(get_db),
):
    appointment = booking_service.book(db, client, data)   # commit shu yerda
    background_tasks.add_task(notify_new_appointment, appointment.id)
    return appointment
```

- Background task **commit'dan keyin** va javob yuborilgandan keyin ishlaydi.
- Task ichida **yangi DB sessiya** oching — so‘rov sessiyasi allaqachon yopilgan bo‘ladi.
- Telegram xatosi foydalanuvchining amalini buzmasligi kerak: `try/except` + log.

### 15.5. Eslatmalar mexanizmi

MVP uchun — oddiy skript + cron:

```bash
python -m app.jobs.send_reminders
```

Skript:

1. `status = confirmed`, `reminder_sent = false` bo‘lgan navbatlarni oladi.
2. Ulardan slot `start_at` hozirdan `REMINDER_MINUTES_BEFORE` daqiqa ichida bo‘lganlarini tanlaydi.
3. Mijozda `telegram_chat_id` bo‘lsa — eslatma yuboradi.
4. `reminder_sent = true` qiladi.

```cron
*/5 * * * * cd /path/to/navbatgo && .venv/bin/python -m app.jobs.send_reminders
```

> `pending` (tasdiqlanmagan) navbatlarga eslatma yuborilmaydi.

### 15.6. Muhim texnik talablar

- `TELEGRAM_BOT_TOKEN`, `BOT_API_SECRET` — faqat `.env` da.
- Telegram bilan ishlash bitta modulda (`app/notifications/telegram.py`), endpoint ichida emas.
- Xabar matnlari alohida funksiyalarda (`format_new_appointment(...)`) — test qilish oson bo‘ladi.

---

## 16. Tavsiya etilgan loyiha tuzilmasi

```
navbatgo/
├── app/
│   ├── main.py                    # FastAPI app, router'lar, exception handler'lar
│   ├── core/
│   │   ├── config.py              # pydantic-settings
│   │   ├── database.py            # engine, SessionLocal, Base, get_db
│   │   ├── security.py            # parol hash, JWT
│   │   └── exceptions.py          # BusinessError
│   ├── models/                    # SQLAlchemy modellari
│   │   ├── user.py
│   │   ├── provider.py
│   │   ├── service.py
│   │   ├── working_hours.py
│   │   ├── time_slot.py
│   │   └── appointment.py
│   ├── schemas/                   # Pydantic sxemalari
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── provider.py
│   │   ├── service.py
│   │   ├── working_hours.py
│   │   ├── time_slot.py
│   │   ├── appointment.py
│   │   └── common.py              # Page[T], ErrorResponse
│   ├── api/
│   │   ├── deps.py                # get_current_user, require_role, get_current_provider
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── provider.py        # provider kabineti
│   │       ├── catalog.py         # ochiq ro‘yxatlar
│   │       ├── appointments.py
│   │       └── telegram.py
│   ├── services/                  # Biznes logika (Service MODELI bilan adashtirmang!)
│   │   ├── booking_service.py     # band qilish, bekor qilish, tasdiqlash
│   │   ├── slot_service.py        # generatsiya, kesishishni tekshirish
│   │   └── provider_service.py
│   ├── notifications/
│   │   ├── telegram.py            # send_message (httpx)
│   │   └── messages.py            # xabar matnlari
│   └── jobs/
│       └── send_reminders.py
├── alembic/
│   ├── env.py
│   └── versions/
├── bot/
│   ├── main.py
│   ├── handlers.py
│   └── api_client.py
├── tests/
│   ├── conftest.py                # test DB, client, fixture'lar
│   ├── test_auth.py
│   ├── test_provider.py
│   ├── test_slots.py
│   ├── test_booking.py
│   └── test_permissions.py
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Kod qayerda yozilishi kerak?

| Qatlam | Vazifasi | Nima bo‘lmasligi kerak |
| --- | --- | --- |
| `models/` | Jadvallar, relationship'lar, constraint'lar | Biznes logika |
| `schemas/` | Kirish validatsiyasi, javob shakli | DB so‘rovlari |
| `services/` | Biznes qoidalar, tranzaksiyalar | `Request`, `HTTPException`, `JSONResponse` |
| `api/` | So‘rovni qabul qilish, dependency'lar, servisni chaqirish | 50 qatorli biznes logika |

> Servis qatlami `HTTPException` emas, `BusinessError` tashlasin. Shunda uni bot yoki skriptdan ham chaqirish mumkin bo‘ladi.

---

## 17. Muhit o‘zgaruvchilari (.env)

Repoda `.env.example` bo‘lishi shart, haqiqiy `.env` esa `.gitignore` da.

```env
# App
APP_NAME=NavbatGo
DEBUG=true
TIMEZONE=Asia/Tashkent

# Database
DATABASE_URL=postgresql+psycopg://navbatgo:navbatgo@localhost:5432/navbatgo
TEST_DATABASE_URL=postgresql+psycopg://navbatgo:navbatgo@localhost:5432/navbatgo_test

# JWT
JWT_SECRET_KEY=change-me-to-long-random-string
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS (frontend keyinchalik ulanadi)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
TELEGRAM_BOT_USERNAME=NavbatGoBot
BOT_API_SECRET=random-long-secret-string
BACKEND_API_URL=http://localhost:8000/api/v1

# Reminders
REMINDER_MINUTES_BEFORE=120
```

### Vaqt bilan ishlash qoidalari

- Barcha `DateTime` ustunlari — `DateTime(timezone=True)` (PostgreSQL'da `timestamptz`).
- Kodda hech qachon `datetime.now()` emas — `datetime.now(timezone.utc)` yoki `datetime.now(ZoneInfo("Asia/Tashkent"))`.
- Slot generatsiyasida `date` + `time` ni birlashtirganda timezone'ni albatta qo‘shing:
  ```python
  start_at = datetime.combine(day, wh.start_time, tzinfo=ZoneInfo(settings.TIMEZONE))
  ```

---

## 18. Loyihani ishga tushirish

Siz yozgan yakuniy README'da shu bo‘lim **sizning loyihangizga mos** holda yozilgan bo‘lishi kerak. Namunaviy ko‘rinish:

```bash
# 1. Klonlash
git clone https://github.com/<username>/navbatgo.git
cd navbatgo

# 2. Virtual muhit
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Kutubxonalar
pip install -r requirements.txt

# 4. .env
cp .env.example .env             # qiymatlarni to‘ldiring

# 5. Bazalar
createdb navbatgo
createdb navbatgo_test

# 6. Migratsiyalar
alembic upgrade head

# 7. Serverni ishga tushirish
uvicorn app.main:app --reload

# 8. Botni alohida terminalda ishga tushirish
python -m bot.main

# 9. Eslatmalarni qo‘lda tekshirish
python -m app.jobs.send_reminders
```

Shundan keyin: **Swagger** — http://localhost:8000/docs

**Yangi migratsiya yaratish:**

```bash
alembic revision --autogenerate -m "add appointments table"
alembic upgrade head
```

> ⚠️ `autogenerate` har doim ham to‘g‘ri ishlamaydi (masalan, Enum o‘zgarishlari, partial index). **Yaratilgan migratsiya faylini har doim o‘qib chiqing.**
> ⚠️ `Base.metadata.create_all()` ni production kodda ishlatmang — jadvallar faqat Alembic orqali yaratiladi.

> **Bonus:** `python -m app.jobs.seed` — 3 ta provider (sartarosh, ustaxona, repetitor), har birida 3–4 xizmat, ish vaqti, keyingi 7 kunlik slotlar va 5 ta mijoz yaratadigan skript.

---

## 19. Testlash

```bash
pytest -v
```

### Test muhiti

- Testlar **alohida test bazasida** ishlaydi (`TEST_DATABASE_URL`), asosiy bazaga tegmaydi.
- `get_db` dependency'si `app.dependency_overrides` orqali test sessiyasiga almashtiriladi.
- Har bir test toza holatdan boshlanadi (tranzaksiyani rollback qilish yoki jadvallarni tozalash).
- Telegram'ga haqiqiy so‘rov yuborilmaydi — `monkeypatch` / `unittest.mock` bilan almashtiriladi.
- `conftest.py` da qayta ishlatiladigan fixture'lar: `client`, `db`, `client_user`, `provider_user`, `provider_profile`, `service`, `available_slot`, `auth_headers(user)`.

### Majburiy test holatlari (minimum)

**Auth:**

- [ ] `client` va `provider` sifatida ro‘yxatdan o‘tish.
- [ ] `role="admin"` bilan ro‘yxatdan o‘tib bo‘lmaydi (`422`).
- [ ] Mavjud email bilan ro‘yxatdan o‘tib bo‘lmaydi.
- [ ] Noto‘g‘ri parol bilan login — `401`.
- [ ] Tokensiz himoyalangan endpoint — `401`.

**Provider:**

- [ ] Profil bir marta yaratiladi, ikkinchisi — `409`.
- [ ] Profilsiz xizmat qo‘shib bo‘lmaydi.
- [ ] Client provider endpointini chaqira olmaydi — `403`.
- [ ] Provider boshqa provider'ning xizmatini tahrirlay olmaydi — `404`.
- [ ] Ish vaqtida `end_time <= start_time` — rad etiladi.

**Slotlar:**

- [ ] Generatsiya ish vaqtiga mos ravishda to‘g‘ri sonli slot yaratadi.
- [ ] Dam olish kunida slot yaratilmaydi.
- [ ] Generatsiyani qayta chaqirish takroriy slot yaratmaydi.
- [ ] Kesishadigan slotni qo‘lda yaratib bo‘lmaydi.
- [ ] `booked` slotni o‘chirib bo‘lmaydi.

**Band qilish (eng muhim):**

- [ ] Mijoz bo‘sh slotni muvaffaqiyatli band qiladi, slot `booked` bo‘ladi.
- [ ] Band qilingan slotni ikkinchi mijoz band qila olmaydi — `409`.
- [ ] Band qilingan slot ochiq slotlar ro‘yxatida ko‘rinmaydi.
- [ ] O‘tgan slotni band qilib bo‘lmaydi.
- [ ] Boshqa provider'ning xizmati bilan slotni band qilib bo‘lmaydi.
- [ ] Nofaol xizmatni band qilib bo‘lmaydi.
- [ ] Navbatda narx va xizmat nomi saqlanadi; keyin xizmat narxi o‘zgarsa ham navbatdagi narx o‘zgarmaydi.
- [ ] Provider band qila olmaydi — `403`.

**Status va bekor qilish:**

- [ ] Provider `pending` navbatni tasdiqlaydi.
- [ ] `cancelled` navbatni tasdiqlab bo‘lmaydi — `409`.
- [ ] Mijoz o‘z navbatini bekor qiladi, slot yana `available` bo‘ladi.
- [ ] Mijoz boshqa mijozning navbatini bekor qila olmaydi — `404`.
- [ ] Bekor qilingan navbat tarixda qoladi (`GET /appointments/my?status=cancelled`).
- [ ] Bekor qilingandan keyin o‘sha slotni boshqa mijoz band qila oladi.

**Telegram va eslatmalar:**

- [ ] Telegram xatosi band qilishni buzmaydi.
- [ ] Noto‘g‘ri `X-Bot-Secret` — `401`/`403`.
- [ ] Eslatma faqat `confirmed` navbatlarga va faqat bir marta yuboriladi.

> **Bonus test:** Ikki parallel so‘rov (`threading`) bilan bir slotni band qilishga urinish — faqat bittasi muvaffaqiyatli bo‘lishi kerak.

---

## 20. Deployment

| Platforma | Izoh |
| --- | --- |
| **Render** | Bepul tarif, PostgreSQL, cron job xizmati bor |
| **Railway** | Tez sozlanadi, PostgreSQL bor |
| **VPS** | Nginx + Gunicorn (Uvicorn worker) + systemd + cron — eng ko‘p narsa o‘rgatadi |

Production'da ishga tushirish:

```bash
alembic upgrade head
gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:8000
```

**Deployment checklist:**

- [ ] `DEBUG=false`.
- [ ] `JWT_SECRET_KEY` — uzun tasodifiy qiymat, faqat muhit o‘zgaruvchisida.
- [ ] Migratsiyalar `alembic upgrade head` orqali qo‘llanadi.
- [ ] `--reload` production'da ishlatilmaydi.
- [ ] `/health` va `/docs` ochiladi.
- [ ] CORS sozlangan.
- [ ] Bot alohida jarayon sifatida ishlayapti.
- [ ] Eslatmalar uchun cron sozlangan.

---

## 21. Kunlik ish rejasi

Har kun oxirida natijani GitHub'ga `push` qiling.

| Kun | Vazifa | Kun oxiridagi natija |
| --- | --- | --- |
| **1** | Repo, virtual muhit, FastAPI skeleti, `config.py`, PostgreSQL ulash, Alembic sozlash, `/health` | `uvicorn` ishlaydi, `alembic upgrade head` xatosiz |
| **2** | `User` modeli, parol hash, JWT, register/login/refresh/me, `get_current_user`, `require_role` | Swagger'da "Authorize" ishlaydi |
| **3** | `ServiceProvider` + `Service` modellari, provider profili va xizmatlar CRUD | Provider profil va xizmat qo‘sha oladi |
| **4** | `WorkingHours`, haftalik ish vaqtini saqlash, validation | `PUT /provider/working-hours` ishlaydi |
| **5** | `TimeSlot`, qo‘lda slot yaratish, kesishish tekshiruvi, bloklash/o‘chirish | Slotlar boshqariladi |
| **6** | Slot generatsiyasi algoritmi + uning testlari | 7 kunlik slotlar to‘g‘ri yaratiladi |
| **7** | Katalog: provider'lar ro‘yxati, xizmatlar, bo‘sh slotlar; pagination, filter | Mijoz bo‘sh vaqtlarni ko‘ra oladi |
| **8** | `Appointment` modeli, partial unique index, band qilish logikasi (row lock bilan) | Band qilish barcha holatlarda to‘g‘ri ishlaydi |
| **9** | Status o‘tishlari: tasdiqlash, bekor qilish (ikki tomondan), tarix | To‘liq navbat lifecycle tayyor |
| **10** | Band qilish va ruxsatlar bo‘yicha testlar | Asosiy biznes qoidalar test bilan qoplangan |
| **11** | Telegram: bot, hisobni bog‘lash, `BackgroundTasks` bilan xabarnomalar (T1–T3) | Xabarlar keladi |
| **12** | Eslatmalar skripti, cron (T4) | Eslatma o‘z vaqtida, bir marta keladi |
| **13** | Qolgan testlar, refactoring, Swagger tavsiflari va misollar | Testlar o‘tadi, Swagger to‘liq |
| **14** | Deployment | Loyiha internetda ishlaydi |
| **15–16** | Zaxira kunlar: xatolarni tuzatish, README, himoyaga tayyorgarlik | Topshirishga tayyor |

> **MVP tugamaguncha bonuslarga o‘tmang.** Eng muhim kunlar — 6, 8 va 9. Ularga ko‘proq vaqt ajrating.

---

## 22. MVP'dan keyingi qo‘shimcha topshiriqlar

MVP to‘liq tayyor bo‘lgandan keyin mentor sizga quyidagilardan **3–5 tasini** alohida topshiradi. Ularni oldindan qilmang.

| # | Qo‘shimcha talab | Nimani o‘rgatadi |
| --- | --- | --- |
| E1 | Mijoz navbatni uchrashuvdan **kamida 2 soat oldin** bekor qila oladi | Mavjud qoidani o‘zgartirish, konfiguratsiya |
| E2 | Ish vaqtiga **tushlik tanaffusi** qo‘shish — tanaffus vaqtida slot yaratilmaydi | Algoritmni kengaytirish, migratsiya |
| E3 | Mijozning bir provider'da bir vaqtning o‘zida **2 tadan ortiq faol navbati** bo‘lmasin | Yangi biznes qoida |
| E4 | `completed` status va uchrashuvdan keyin mijoz **reyting (1–5) va izoh** qoldirishi | Yangi model, agregatsiya (o‘rtacha reyting) |
| E5 | Uchrashuvga 1 soat qolganda ham tasdiqlanmagan `pending` navbatlar **avtomatik bekor** qilinsin | Fon jarayonlari |
| E6 | Provider uchun **statistika**: kunlik/oylik navbatlar soni, daromad, bekor qilinish foizi | Aggregation so‘rovlari |
| E7 | Provider **ta’til kunlarini** belgilay oladi — bu kunlarda slot yaratilmaydi | Yangi model, istisno sanalar |
| E8 | Bot'da `/mynext` — mijozning eng yaqin navbati; inline tugma bilan bekor qilish | Bot ↔ API integratsiyasini kengaytirish |
| E9 | **Docker** + `docker-compose` (api + db + bot) | Konteynerlash |
| E10 | **Async SQLAlchemy** ga o‘tish | Async/await, `AsyncSession` |

---

## 23. Git bilan ishlash qoidalari

- `main` branch har doim **ishlaydigan** holatda bo‘lsin.
- Har bir katta funksiya uchun alohida branch: `feature/auth`, `feature/slots`, `feature/booking`, `feature/telegram`.
- Kichik va ma’noli commit'lar. Bitta commit — bitta mantiqiy o‘zgarish.
- Migratsiya fayli shu modelni o‘zgartirgan commit bilan **birga** commit qilinsin.
- Commit xabarlari formati:

```
feat: slot generatsiyasi endpointi qo‘shildi
fix: timezone tufayli slotlar 5 soat siljib yaratilishi tuzatildi
test: band qilish biznes qoidalari uchun testlar
refactor: band qilish logikasi booking_service.py ga ko‘chirildi
docs: README ga ishga tushirish bo‘limi qo‘shildi
```

- **Hech qachon** commit qilinmaydi: `.env`, `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, IDE sozlamalari.
- "Hamma kod oxirgi kuni bitta commit'da" — **qabul qilinmaydi**.

---

## 24. AI Agentlardan foydalanish qoidalari

AI Agentlar (Claude Code, Cursor, Codex va boshqalar) **taqiqlanmaydi**. Real ish muhitida ular bilan ishlay olish — muhim ko‘nikma.

### Sizning asosiy mas’uliyatingiz (backend)

- Database modellarini loyihalash.
- API endpointlarni yaratish.
- Business logic yozish.
- Validation va permissions.
- Xatolarni tuzatish.
- Test qilish.

### AI — texnik yordamchi

- Kodni tushuntirish.
- Xatolarni topish.
- Kodni review qilish.
- Muqobil yechim taklif qilish.
- Test case yozishda yordam berish.

### Qoidalar

1. **AI yozgan kod ham sizning javobgarligingizda.** Har bir qatorni tushunishingiz, ishga tushirishingiz, tekshirishingiz va himoya qilishingiz kerak.
2. Tushunmagan kodingizni commit qilmang. Avval AI'dan tushuntirib berishini so‘rang.
3. Vazifani kichik qismlarga bo‘ling: "butun loyihani yozib ber" emas, "slot generatsiyasi funksiyasini yozamiz, mana talablar".
4. **Ehtiyot bo‘ling:** AI ko‘pincha eski SQLAlchemy 1.x (`session.query(...)`, `Column(...)`) va Pydantic v1 (`orm_mode`, `.dict()`) sintaksisini taklif qiladi. Bu loyihada **SQLAlchemy 2.0** (`select()`, `Mapped`, `mapped_column`) va **Pydantic v2** (`model_config = ConfigDict(from_attributes=True)`, `.model_dump()`) ishlatiladi.
5. AI yaratgan Alembic migratsiyasini ham, `autogenerate` natijasini ham albatta o‘qing.
6. Himoyada mentor istalgan fayl va istalgan qatorni so‘rashi mumkin. "Buni AI yozgan" — javob emas.

---

## 25. Baholash mezonlari

| Mezon | Ball | Nimaga qaraladi |
| --- | :---: | --- |
| **Funksionallik** | 25 | Provider va mijozning barcha funksiyalari ishlaydi, biznes qoidalar bajariladi |
| **Backend va API** | 25 | RESTful dizayn, status kodlar, role-based access, validation, qatlamlarga ajratish, Swagger |
| **Database design** | 15 | To‘g‘ri modellar, relationship'lar, constraint'lar, partial index, Alembic migratsiyalari |
| **API'ning frontend'ga tayyorligi** | 10 | Yagona javob va xato formati, pagination, CORS, to‘liq hujjat |
| **Telegram Bot** | 10 | Bog‘lash, T1–T3 xabarnomalar, T4 eslatma |
| **Testing** | 5 | Majburiy test holatlari yozilgan va o‘tadi |
| **Project defense** | 10 | Kodni tushuntirish, yangi talabni mustaqil kiritish |
| **Jami** | **100** | |

**Qo‘shimcha ballar (+10 gacha):** parallel band qilish testi, Docker, GitHub Actions, barqaror deployment, seed skript, toza commit tarixi.

**Ball kamaytiriladigan holatlar:**

- `.env`, bot tokeni yoki `JWT_SECRET_KEY` GitHub'ga yuklangan.
- Loyiha README bo‘yicha ishga tushmaydi yoki migratsiyalar ishlamaydi.
- Bir slotni ikki mijoz band qila oladi.
- Mijoz boshqa mijozning navbatini ko‘ra yoki bekor qila oladi.
- Provider boshqa provider'ning ma’lumotlarini o‘zgartira oladi.
- Bekor qilingan navbatlar bazadan o‘chirib yuboriladi.

---

## 26. Loyiha himoyasi

Himoya taxminan **30–40 daqiqa** davom etadi:

1. **Demo (7–10 daq.)** — Swagger orqali to‘liq oqim:
   provider ro‘yxatdan o‘tadi → profil → xizmatlar → ish vaqti → slotlar generatsiyasi →
   mijoz ro‘yxatdan o‘tadi → provider'ni topadi → bo‘sh slotni band qiladi → provider'ga Telegram xabar →
   provider tasdiqlaydi → mijozga xabar → bekor qilish → slot yana bo‘sh.
2. **Kod bo‘yicha savollar (10 daq.)** — masalan:
   - Ikki mijoz bir vaqtda bitta slotni band qilsa nima bo‘ladi? Kodda buni nima to‘xtatadi?
   - Partial unique index nima va nega oddiy `unique` yetarli emas?
   - `with_for_update()` aynan nimani qulflaydi va qachongacha?
   - Nega navbatda narx nusxalanadi?
   - `Depends` qanday ishlaydi? `get_current_provider` qaysi dependency'larga tayanadi?
   - Begona navbat uchun nega `403` emas, `404` qaytaramiz?
   - `BackgroundTasks` qachon ishga tushadi? Telegram ishlamasa nima bo‘ladi?
   - `422` va `400` ning farqi nima?
   - Timezone noto‘g‘ri bo‘lsa, slotlar bilan qanday muammo chiqadi?
3. **Yangi talab (15–20 daq.)** — loyihada bo‘lmagan **bitta yangi talab** beriladi va siz uni mustaqil (AI Agent yordamida ham mumkin) kiritasiz. Misollar:
   - Navbat band qilish uchun mijozning **telefon raqami majburiy** bo‘lsin.
   - Mijoz bir kunda bitta provider'da faqat **bitta** navbat ola olsin.
   - Provider navbatni bekor qilganda **sabab majburiy**, mijoz bekor qilganda esa ixtiyoriy bo‘lsin — ikkalasi tarixda ko‘rinsin.
   - Xizmat davomiyligi 60 daqiqa bo‘lsa, ketma-ket **ikkita** 30 daqiqalik slot band qilinsin.

---

## 27. Topshirish tartibi va yakuniy checklist

### Topshiriladigan narsalar

1. **GitHub repozitoriy** havolasi.
2. **Deploy qilingan** API va Swagger havolasi.
3. **Telegram bot** username'i.
4. Mentor uchun test hisoblar (1 provider, 1 client) — alohida, xavfsiz kanal orqali, README'da emas.
5. *(Bonus)* Postman collection yoki 5 daqiqalik demo video.

### Sizning README'ingizda bo‘lishi kerak

Loyihani tugatgach, bu topshiriq README'sini **o‘z loyihangiz README'si** bilan almashtiring:

- Loyiha nomi va qisqa tavsifi.
- Texnologiyalar.
- Lokal ishga tushirish (migratsiyalar bilan).
- `.env` o‘zgaruvchilari tavsifi.
- Swagger havolasi va asosiy endpointlar.
- ER diagramma va navbat status diagrammasi.
- Deploy havolasi va bot username'i.
- Testlarni ishga tushirish.
- *(Ixtiyoriy)* Duch kelgan eng qiyin muammo va uni qanday hal qilganingiz.

### Yakuniy checklist

**Asosiy:**

- [ ] JWT authentication, `client` / `provider` rollari.
- [ ] Provider: profil, xizmatlar, ish vaqti, slotlar (qo‘lda va generatsiya), navbatlarni boshqarish.
- [ ] Mijoz: katalog, bo‘sh slotlar, band qilish, bekor qilish, tarix.
- [ ] Pagination va filterlar.

**Biznes qoidalar:**

- [ ] BR-1 … BR-17 — barchasi backend'da tekshiriladi.
- [ ] Partial unique index (`time_slot_id` + faol statuslar).
- [ ] Band qilishda `SELECT ... FOR UPDATE`.
- [ ] Status o‘tishlari bitta joyda boshqariladi.

**Database:**

- [ ] 6 ta model, to‘g‘ri relationship'lar.
- [ ] Barcha jadvallar Alembic migratsiyalari orqali yaratiladi.
- [ ] `timestamptz` va to‘g‘ri timezone.

**Telegram:**

- [ ] Hisobni bog‘lash.
- [ ] T1, T2, T3 xabarnomalar.
- [ ] T4 eslatma — o‘z vaqtida va bir marta.

**Sifat:**

- [ ] Swagger: tag'lar, tavsiflar, misollar, xato javoblari.
- [ ] Yagona xato formati (`detail` + `code`).
- [ ] Majburiy testlar yozilgan va o‘tadi.
- [ ] `.env.example` bor, `.env` repoda yo‘q.
- [ ] Loyiha deploy qilingan.
- [ ] README to‘liq.

---

## 28. Ko‘p uchraydigan xatolar va maslahatlar

**1. Race condition — loyihaning asosiy tuzog‘i.**
"Slot bo‘shmi?" deb tekshirib, keyin band qilish — ikki parallel so‘rovda ikkalasi ham "bo‘sh" deb ko‘radi. Ikki qavatli himoya kerak:

```python
slot = db.scalar(
    select(TimeSlot).where(TimeSlot.id == data.time_slot_id).with_for_update()
)
if slot is None:
    raise BusinessError("slot_not_found", "Vaqt topilmadi.", 404)
if slot.status != SlotStatus.AVAILABLE:
    raise BusinessError("slot_not_available", "Bu vaqt allaqachon band qilingan.", 409)
# ... appointment yaratish, slot.status = BOOKED, commit
```

Va DB darajasida partial unique index — agar kodda xato bo‘lsa ham, baza ikkinchi faol navbatga yo‘l qo‘ymaydi. `IntegrityError` ni ushlab, `409` ga aylantiring.

**2. Timezone xatolari.**
Eng ko‘p uchraydigan xato: slotlar 5 soat siljib yaratiladi yoki "o‘tgan slot" tekshiruvi noto‘g‘ri ishlaydi. Barcha `datetime` lar timezone-aware bo‘lsin.

**3. N+1 so‘rovlar.**
Navbatlar ro‘yxatida har bir navbat uchun `appointment.provider`, `appointment.time_slot` alohida so‘rov bilan yuklanadi. `selectinload()` / `joinedload()` ishlating. SQL so‘rovlarni ko‘rish uchun `create_engine(..., echo=True)`.

**4. Kirish va chiqish uchun bitta sxema.**
`UserCreate` da `password` bor, `UserRead` da bo‘lmasligi kerak. Har doim alohida sxemalar va `response_model` ishlating.

**5. Servis qatlamida `HTTPException`.**
Biznes logika HTTP haqida bilmasligi kerak. `BusinessError` tashlang — uni exception handler HTTP javobga aylantiradi.

**6. Background task'da yopilgan sessiya.**
`BackgroundTasks` ga `db` sessiyasini yoki ORM obyektini emas, faqat **ID** ni bering va task ichida yangi sessiya oching.

**7. Bekor qilingan navbatni o‘chirish.**
BR-5 bo‘yicha tarix saqlanishi shart. `DELETE` emas — `status = cancelled`.

**8. Slotni bekor qilishda ozod qilmaslik.**
Navbat bekor qilinganda slot `available` ga qaytishi kerak (agar hali kelajakda bo‘lsa). Aks holda vaqt "abadiy band" bo‘lib qoladi.

**9. Alembic'ni chetlab o‘tish.**
`Base.metadata.create_all()` bilan ishlab, oxirida migratsiya yozishga urinish — katta bosh og‘rig‘i. 1-kundan Alembic bilan ishlang.

**10. Mentor bilan bog‘lanmaslik.**
Bir muammo ustida 2 soatdan ortiq qolib ketsangiz — savol bering: nima qilmoqchi edingiz, nima qildingiz, qanday xato chiqdi (to‘liq matn), nimalarni sinab ko‘rdingiz.

---

## 29. Foydali manbalar

- [FastAPI hujjatlari](https://fastapi.tiangolo.com/)
- [FastAPI — Security, OAuth2 va JWT](https://fastapi.tiangolo.com/tutorial/security/)
- [FastAPI — Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI — Bigger Applications (APIRouter)](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [FastAPI — Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)
- [FastAPI — Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy 2.0 Unified Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/)
- [SQLAlchemy — ORM Relationships](https://docs.sqlalchemy.org/en/20/orm/basic_relationships.html)
- [SQLAlchemy — `with_for_update`](https://docs.sqlalchemy.org/en/20/core/selectable.html#sqlalchemy.sql.expression.Select.with_for_update)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [Pydantic v2](https://docs.pydantic.dev/latest/)
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [PostgreSQL — Partial Indexes](https://www.postgresql.org/docs/current/indexes-partial.html)
- [PostgreSQL — Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html)
- [aiogram 3](https://docs.aiogram.dev/)
- [Telegram Bot API](https://core.telegram.org/bots/api)

---

**Omad! 🚀** Bu loyihada eng muhimi — **ma’lumotlar yaxlitligi**: bitta vaqt — bitta mijoz, har kim faqat o‘zinikini boshqaradi, hech narsa izsiz yo‘qolmaydi. Shu uchta tamoyilni himoyada ishonch bilan tushuntira olsangiz — loyiha muvaffaqiyatli.
