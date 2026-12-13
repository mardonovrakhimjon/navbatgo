from datetime import date, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.user import User, UserRole
from app.schemas.time_slot import TimeSlotGenerateRequest
from app.schemas.working_hours import WorkingHoursBulkUpdate, WorkingHoursDayInput
from app.services import provider_service, slot_service

PROVIDERS_DATA = [
    {
        "email": "barber.aziz@navbatgo.uz",
        "full_name": "Azizbek Rahimov",
        "phone_number": "+998901112233",
        "business_name": "Barber Aziz",
        "category": ProviderCategory.BARBERSHOP,
        "description": "Erkaklar sartaroshxonasi. 10 yillik tajriba.",
        "address": "Toshkent, Chilonzor 9-kvartal, 12-uy",
        "services": [
            ("Soch olish", "Klassik yoki zamonaviy soch turmagi", 80000, 30),
            ("Soqol olish", "Soqolni tekislash va parvarish", 50000, 30),
            ("Soch + Soqol", "To'liq kompleks xizmat", 120000, 60),
        ],
    },
    {
        "email": "pc.doctor@navbatgo.uz",
        "full_name": "Jasur Toshmatov",
        "phone_number": "+998902223344",
        "business_name": "PC Doctor",
        "category": ProviderCategory.REPAIR,
        "description": "Noutbuk va kompyuterlarni tezkor ta'mirlash markazi.",
        "address": "Toshkent, Yunusobod 4-mavze, 8-uy",
        "services": [
            ("Diagnostika", "To'liq texnik ko'rik", 50000, 30),
            ("Noutbuk tozalash", "Changdan tozalash va termopasta almashtirish", 150000, 60),
            ("OS o'rnatish", "Windows/Linux va dasturlar o'rnatish", 100000, 60),
        ],
    },
    {
        "email": "math.tutor@navbatgo.uz",
        "full_name": "Dilnoza Karimova",
        "phone_number": "+998903334455",
        "business_name": "Matematika Repetitor",
        "category": ProviderCategory.TUTOR,
        "description": "DTM va xalqaro imtihonlarga individual tayyorlov.",
        "address": "Toshkent, Mirzo Ulug'bek tumani, 24-uy",
        "services": [
            ("Individual dars (60 daq)", "Maktab va abituriyentlar uchun", 100000, 60),
            ("DTM test tahlili", "Blok testlar tahlili", 80000, 45),
            ("Intensiv tayyorlov", "Chuqurlashtirilgan mashg'ulot", 150000, 90),
        ],
    },
]

CLIENTS_DATA = [
    ("client1@navbatgo.uz", "Sardor Alimov", "+998901000001"),
    ("client2@navbatgo.uz", "Malika Umarova", "+998901000002"),
    ("client3@navbatgo.uz", "Bobur Qodirov", "+998901000003"),
    ("client4@navbatgo.uz", "Zarina Yusupova", "+998901000004"),
    ("client5@navbatgo.uz", "Otabek Nazarov", "+998901000005"),
]


def _default_week_payload() -> WorkingHoursBulkUpdate:
    """Dushanba-Juma 09:00-18:00, Shanba 10:00-15:00, Yakshanba dam olish kuni."""
    days = []
    for weekday in range(5):
        days.append(
            WorkingHoursDayInput(
                weekday=weekday,
                start_time=time(9, 0),
                end_time=time(18, 0),
                is_day_off=False,
            )
        )
    days.append(
        WorkingHoursDayInput(
            weekday=5,
            start_time=time(10, 0),
            end_time=time(15, 0),
            is_day_off=False,
        )
    )
    days.append(
        WorkingHoursDayInput(
            weekday=6,
            start_time=None,
            end_time=None,
            is_day_off=True,
        )
    )
    return WorkingHoursBulkUpdate(days=days)


def seed_database(db: Session) -> dict[str, int]:
    """Bazaga namunaviy provider, xizmat, ish vaqti, slot va mijozlarni idempotent tarzda yozadi."""
    created_providers = 0
    created_clients = 0
    created_slots = 0

    today = date.today()
    tz = ZoneInfo(settings.TIMEZONE)
    _ = tz  # TIMEZONE sozlamasi mavjudligini tasdiqlaydi
    week_payload = _default_week_payload()

    for p_data in PROVIDERS_DATA:
        user = db.scalar(select(User).where(User.email == p_data["email"]))
        if user is None:
            user = User(
                email=p_data["email"],
                hashed_password=hash_password("SeedPass123!"),
                full_name=p_data["full_name"],
                phone_number=p_data["phone_number"],
                role=UserRole.PROVIDER,
            )
            db.add(user)
            db.flush()

        provider = db.scalar(
            select(ServiceProvider).where(ServiceProvider.user_id == user.id)
        )
        if provider is None:
            provider = ServiceProvider(
                user_id=user.id,
                business_name=p_data["business_name"],
                category=p_data["category"],
                description=p_data["description"],
                address=p_data["address"],
                phone_number=p_data["phone_number"],
            )
            db.add(provider)
            db.flush()
            created_providers += 1

            for svc_name, svc_desc, svc_price, svc_duration in p_data["services"]:
                db.add(
                    Service(
                        provider_id=provider.id,
                        name=svc_name,
                        description=svc_desc,
                        price=svc_price,
                        duration_minutes=svc_duration,
                        is_active=True,
                    )
                )
            db.commit()

            provider_service.put_working_hours(db, provider, week_payload)
            gen_result = slot_service.generate_slots(
                db,
                provider,
                TimeSlotGenerateRequest(
                    date_from=today,
                    date_to=today + timedelta(days=6),
                    slot_minutes=30,
                ),
            )
            created_slots += gen_result.created

    for email, full_name, phone in CLIENTS_DATA:
        existing_client = db.scalar(select(User).where(User.email == email))
        if existing_client is None:
            db.add(
                User(
                    email=email,
                    hashed_password=hash_password("SeedPass123!"),
                    full_name=full_name,
                    phone_number=phone,
                    role=UserRole.CLIENT,
                )
            )
            created_clients += 1

    db.commit()
    return {
        "providers_created": created_providers,
        "clients_created": created_clients,
        "slots_created": created_slots,
    }


def main() -> None:
    """CLI orqali seed skriptni ishga tushiradi."""
    with SessionLocal() as db:
        result = seed_database(db)
    print(f"Seed yakunlandi: {result}")


if __name__ == "__main__":
    main()
