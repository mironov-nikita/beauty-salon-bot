from aiogram.filters.callback_data import CallbackData
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from data import SERVICES, masters_for

WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]


class ServiceCb(CallbackData, prefix="srv"):
    service_id: str


class MasterCb(CallbackData, prefix="mst"):
    master_id: str


class DateCb(CallbackData, prefix="day"):
    day: str


class HourCb(CallbackData, prefix="hr"):
    hour: int


class ConfirmCb(CallbackData, prefix="ok"):
    yes: bool


class CancelCb(CallbackData, prefix="del"):
    id: int


class AdminCancelCb(CallbackData, prefix="adel"):
    id: int


def services_kb():
    kb = InlineKeyboardBuilder()
    for s_id, s in SERVICES.items():
        kb.button(text=f"{s['name']}, {s['price']} грн", callback_data=ServiceCb(service_id=s_id))
    kb.adjust(1)
    return kb.as_markup()


def masters_kb(service_id):
    kb = InlineKeyboardBuilder()
    for m_id, m in masters_for(service_id).items():
        kb.button(text=m["name"], callback_data=MasterCb(master_id=m_id))
    kb.adjust(2)
    return kb.as_markup()


def dates_kb(days):
    kb = InlineKeyboardBuilder()
    for day in days:
        kb.button(text=f"{WEEKDAYS[day.weekday()]} {day:%d.%m}", callback_data=DateCb(day=day.isoformat()))
    kb.adjust(3)
    return kb.as_markup()


def hours_kb(hours):
    kb = InlineKeyboardBuilder()
    for hour in hours:
        kb.button(text=f"{hour}:00", callback_data=HourCb(hour=hour))
    kb.adjust(4)
    return kb.as_markup()


def confirm_kb():
    kb = InlineKeyboardBuilder()
    kb.button(text="Підтвердити", callback_data=ConfirmCb(yes=True))
    kb.button(text="Скасувати", callback_data=ConfirmCb(yes=False))
    return kb.as_markup()


def my_kb(items):
    kb = InlineKeyboardBuilder()
    for b in items:
        kb.button(text=f"Скасувати {b['day']:%d.%m} {b['hour']}:00", callback_data=CancelCb(id=b["id"]))
    kb.adjust(1)
    return kb.as_markup()


def admin_kb(items):
    kb = InlineKeyboardBuilder()
    for b in items:
        kb.button(text=f"Скасувати {b['hour']}:00 {b['name']}", callback_data=AdminCancelCb(id=b["id"]))
    kb.adjust(1)
    return kb.as_markup()


def phone_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Надіслати номер", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
