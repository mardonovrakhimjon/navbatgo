from datetime import time

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class WorkingHoursDayInput(BaseModel):
    """Bir hafta kuni uchun ish vaqti kiruvchi sxemasi."""

    weekday: int = Field(ge=0, le=6)
    start_time: time | None = None
    end_time: time | None = None
    is_day_off: bool = False

    @model_validator(mode="after")
    def validate_times(self) -> "WorkingHoursDayInput":
        """Dam olish kuni bo'lmasa start_time va end_time to'g'riligini tekshiradi."""
        if self.is_day_off:
            self.start_time = None
            self.end_time = None
            return self
        if self.start_time is None or self.end_time is None:
            raise ValueError("Ish kuni uchun start_time va end_time majburiy.")
        if self.end_time <= self.start_time:
            raise ValueError("end_time start_time dan katta bo'lishi kerak.")
        return self


class WorkingHoursBulkUpdate(BaseModel):
    """Haftaning barcha 7 kuni uchun ish vaqtini bir so'rovda saqlash sxemasi."""

    days: list[WorkingHoursDayInput] = Field(min_length=7, max_length=7)

    @field_validator("days")
    @classmethod
    def validate_all_weekdays_present(
        cls,
        value: list[WorkingHoursDayInput],
    ) -> list[WorkingHoursDayInput]:
        """0 dan 6 gacha har bir hafta kuni faqat bir marta kelganini tekshiradi."""
        weekdays = [day.weekday for day in value]
        if set(weekdays) != set(range(7)):
            raise ValueError("0 dan 6 gacha barcha hafta kunlari bir martadan kiritilishi shart.")
        return value


class WorkingHoursRead(BaseModel):
    """Hafta kuni ish vaqti javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    weekday: int
    start_time: time | None
    end_time: time | None
    is_day_off: bool
