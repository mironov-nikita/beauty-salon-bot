from datetime import date

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

import keyboards as kb
from config import ADMIN_ID
from data import MASTERS, SALON_NAME, SERVICES, available_dates, book, free_hours, user_bookings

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
        f"Вітаємо в салоні краси «{SALON_NAME}»! 💇‍♀️💅\n"
        "Тут можна записатися на стрижку або манікюр.\n\n"
        "⚠️ Це демо-бот, салон вигаданий.\n\n"
        "/book — записатися\n"
        "/my — мої записи\n"
        "/cancel — скасувати запис, який зараз оформлюєте"
    )


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Добре, скасовано.", reply_markup=ReplyKeyboardRemove())


@router.message(Command("my"))
async def my_bookings(message: Message):
    items = user_bookings(message.from_user.id)
    if not items:
        await message.answer("У вас поки немає записів. /book — записатися")
        return
    lines = ["Ваші записи:"]
    for master_id, day, hour, b in items:
        lines.append(f"• {day:%d.%m} о {hour}:00 — {SERVICES[b['service']]['name']}, майстер {MASTERS[master_id]['name']}")
    await message.answer("\n".join(lines))


# 1. service
@router.message(Command("book"))
async def choose_service(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(Booking.service)
    await message.answer("Оберіть послугу:", reply_markup=kb.services_kb())


# 2. master
@router.callback_query(Booking.service, kb.ServiceCb.filter())
async def choose_master(call: CallbackQuery, callback_data: kb.ServiceCb, state: FSMContext):
    await state.update_data(service=callback_data.service_id)
    await state.set_state(Booking.master)
    await call.message.edit_text("Оберіть майстра:", reply_markup=kb.masters_kb(callback_data.service_id))


# 3. date
@router.callback_query(Booking.master, kb.MasterCb.filter())
async def choose_day(call: CallbackQuery, callback_data: kb.MasterCb, state: FSMContext):
    await state.update_data(master=callback_data.master_id)
    await state.set_state(Booking.day)
    await call.message.edit_text("Оберіть дату:", reply_markup=kb.dates_kb(available_dates()))


# 4. time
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
    await call.message.edit_text(f"{day:%d.%m} — оберіть час:", reply_markup=kb.hours_kb(hours))


# 5. name
@router.callback_query(Booking.hour, kb.HourCb.filter())
async def ask_name(call: CallbackQuery, callback_data: kb.HourCb, state: FSMContext):
    await state.update_data(hour=callback_data.hour)
    await state.set_state(Booking.name)
    await call.message.edit_text("Як вас звати?")


# 6. phone
@router.message(Booking.name, F.text)
async def ask_phone(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip()[:50])
    await state.set_state(Booking.phone)
    await message.answer("Надішліть номер телефону кнопкою нижче 👇", reply_markup=kb.phone_kb())


# 7. confirm
@router.message(Booking.phone, F.contact)
async def confirm(message: Message, state: FSMContext):
    await state.update_data(phone=message.contact.phone_number)
    data = await state.get_data()
    await state.set_state(Booking.confirm)
    await message.answer("Дякуємо!", reply_markup=ReplyKeyboardRemove())
    await message.answer(
        "Перевірте запис:\n\n" + booking_text(data),
        reply_markup=kb.confirm_kb(),
    )


@router.message(Booking.phone)
async def phone_wrong(message: Message):
    await message.answer("Будь ласка, натисніть кнопку «📱 Надіслати номер»", reply_markup=kb.phone_kb())


@router.callback_query(Booking.confirm, kb.ConfirmCb.filter())
async def finish(call: CallbackQuery, callback_data: kb.ConfirmCb, state: FSMContext, bot: Bot):
    data = await state.get_data()
    await state.clear()
    if not callback_data.yes:
        await call.message.edit_text("Запис скасовано. /book — почати знову")
        return

    day = date.fromisoformat(data["day"])
    ok = book(data["master"], day, data["hour"], data["service"], data["name"], data["phone"], call.from_user.id)
    if not ok:
        await call.message.edit_text("На жаль, цей час щойно зайняли 😔 /book — обрати інший")
        return

    await call.message.edit_text("✅ Ви записані!\n\n" + booking_text(data))
    if ADMIN_ID:
        await bot.send_message(ADMIN_ID, "🆕 Новий запис\n\n" + booking_text(data) + f"\nТелефон: {data['phone']}")


def booking_text(data):
    day = date.fromisoformat(data["day"])
    service = SERVICES[data["service"]]
    return (
        f"Послуга: {service['name']} ({service['price']} грн)\n"
        f"Майстер: {MASTERS[data['master']]['name']}\n"
        f"Дата: {day:%d.%m} о {data['hour']}:00\n"
        f"Ім'я: {data['name']}"
    )
