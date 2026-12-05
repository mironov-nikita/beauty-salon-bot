from datetime import date

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

import keyboards as kb
from config import ADMIN_ID
from data import (MASTERS, SALON_NAME, SERVICES, available_dates, book, cancel_booking, day_bookings,
                  free_hours, user_bookings)

router = Router()


class Booking(StatesGroup):
    service = State()
    master = State()
    day = State()
    hour = State()
    name = State()
    phone = State()
    confirm = State()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f'Привіт! Це бот салону краси "{SALON_NAME}". '
        "Тут можна записатися на стрижку або манікюр.\n\n"
        "Салон вигаданий, бот зроблений як демо.\n\n"
        "/book записатися\n"
        "/my мої записи\n"
        "/cancel якщо передумали під час запису"
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Добре, скасовано.", reply_markup=ReplyKeyboardRemove())


def short(b):
    return f"{b['day']:%d.%m} о {b['hour']}:00, {SERVICES[b['service']]['name']}, майстер {MASTERS[b['master']]['name']}"


@router.message(Command("my"))
async def my_bookings(message: Message):
    items = user_bookings(message.from_user.id)
    if not items:
        await message.answer("Записів поки немає. Записатися можна через /book")
        return
    text = "Ваші записи:\n" + "\n".join(short(b) for b in items)
    await message.answer(text, reply_markup=kb.my_kb(items))


@router.callback_query(kb.CancelCb.filter())
async def cancel_my(call: CallbackQuery, callback_data: kb.CancelCb, bot: Bot):
    b = cancel_booking(callback_data.id, call.from_user.id)
    if not b:
        await call.answer("Запис вже скасовано", show_alert=True)
        return
    await call.answer("Скасовано")
    items = user_bookings(call.from_user.id)
    if items:
        await call.message.edit_text("Ваші записи:\n" + "\n".join(short(b) for b in items), reply_markup=kb.my_kb(items))
    else:
        await call.message.edit_text("Записів більше немає. Записатися можна через /book")
    if ADMIN_ID:
        await bot.send_message(ADMIN_ID, f"Клієнт скасував запис: {short(b)}, {b['name']}, {b['phone']}")


def today_text():
    items = day_bookings(date.today())
    if not items:
        return "На сьогодні записів немає", None
    lines = [f"Записи на {date.today():%d.%m}:"]
    for b in items:
        lines.append(f"{b['hour']}:00 {MASTERS[b['master']]['name']}: {SERVICES[b['service']]['name']}, {b['name']}, {b['phone']}")
    return "\n".join(lines), kb.admin_kb(items)


@router.message(Command("today"), F.from_user.id == ADMIN_ID)
async def today(message: Message):
    text, markup = today_text()
    await message.answer(text, reply_markup=markup)


@router.callback_query(kb.AdminCancelCb.filter(), F.from_user.id == ADMIN_ID)
async def admin_cancel(call: CallbackQuery, callback_data: kb.AdminCancelCb, bot: Bot):
    b = cancel_booking(callback_data.id)
    if not b:
        await call.answer("Запис вже скасовано", show_alert=True)
        return
    await call.answer("Скасовано")
    text, markup = today_text()
    await call.message.edit_text(text, reply_markup=markup)
    try:
        await bot.send_message(b["user_id"], f"На жаль, ваш запис скасовано салоном: {short(b)}. Записатися знову: /book")
    except Exception:
        pass


@router.message(Command("book"))
async def choose_service(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Booking.service)
    await message.answer("Оберіть послугу:", reply_markup=kb.services_kb())


@router.callback_query(Booking.service, kb.ServiceCb.filter())
async def choose_master(call: CallbackQuery, callback_data: kb.ServiceCb, state: FSMContext):
    await state.update_data(service=callback_data.service_id)
    await state.set_state(Booking.master)
    await call.message.edit_text("Оберіть майстра:", reply_markup=kb.masters_kb(callback_data.service_id))


@router.callback_query(Booking.master, kb.MasterCb.filter())
async def choose_day(call: CallbackQuery, callback_data: kb.MasterCb, state: FSMContext):
    await state.update_data(master=callback_data.master_id)
    await state.set_state(Booking.day)
    await call.message.edit_text("Оберіть дату:", reply_markup=kb.dates_kb(available_dates()))


@router.callback_query(Booking.day, kb.DateCb.filter())
async def choose_hour(call: CallbackQuery, callback_data: kb.DateCb, state: FSMContext):
    data = await state.get_data()
    day = date.fromisoformat(callback_data.day)
    hours = free_hours(data["master"], day)
    if not hours:
        await call.answer("На цей день вільного часу немає, оберіть інший", show_alert=True)
        return
    await state.update_data(day=callback_data.day)
    await state.set_state(Booking.hour)
    await call.message.edit_text(f"Вільний час на {day:%d.%m}:", reply_markup=kb.hours_kb(hours))


@router.callback_query(Booking.hour, kb.HourCb.filter())
async def ask_name(call: CallbackQuery, callback_data: kb.HourCb, state: FSMContext):
    await state.update_data(hour=callback_data.hour)
    await state.set_state(Booking.name)
    await call.message.edit_text("Як вас звати?")


@router.message(Booking.name, F.text)
async def ask_phone(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip()[:50])
    await state.set_state(Booking.phone)
    await message.answer("Тепер номер телефону, кнопка внизу", reply_markup=kb.phone_kb())


@router.message(Booking.phone, F.contact)
async def confirm(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    data = await state.get_data()
    await state.set_state(Booking.confirm)
    await message.answer("Дякую, номер є.", reply_markup=ReplyKeyboardRemove())
    await message.answer(
        "Перевірте, чи все правильно:\n\n" + booking_text(data),
        reply_markup=kb.confirm_kb(),
    )


@router.message(Booking.phone)
async def phone_wrong(message: Message):
    await message.answer('Натисніть кнопку "Надіслати номер" внизу', reply_markup=kb.phone_kb())


@router.callback_query(Booking.confirm, kb.ConfirmCb.filter())
async def finish(call: CallbackQuery, callback_data: kb.ConfirmCb, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()
    if not callback_data.yes:
        await call.message.edit_text("Запис скасовано. Почати знову: /book")
        return

    day = date.fromisoformat(data["day"])
    ok = book(data["master"], day, data["hour"], data["service"], data["name"], data["phone"], call.from_user.id)
    if not ok:
        await call.message.edit_text("Поки ви обирали, цей час хтось зайняв. Спробуйте інший: /book")
        return

    await call.message.edit_text("Готово, ви записані!\n\n" + booking_text(data))
    if ADMIN_ID:
        await bot.send_message(ADMIN_ID, "Новий запис\n\n" + booking_text(data) + f"\nТелефон: {data['phone']}")


def booking_text(data):
    day = date.fromisoformat(data["day"])
    service = SERVICES[data["service"]]
    return (
        f"Послуга: {service['name']} ({service['price']} грн)\n"
        f"Майстер: {MASTERS[data['master']]['name']}\n"
        f"Дата: {day:%d.%m} о {data['hour']}:00\n"
        f"Ім'я: {data['name']}"
    )


@router.callback_query()
async def old_button(call: CallbackQuery):
    await call.answer("Ця кнопка вже не працює, почніть знову: /book", show_alert=True)


@router.message()
async def unknown(message: Message):
    await message.answer("Не зрозумів. /book записатися, /my мої записи")
