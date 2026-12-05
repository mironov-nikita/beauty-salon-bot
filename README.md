# beauty-salon-bot

Telegram bot for booking appointments in a beauty salon (haircuts, manicure). Python + aiogram 3 + SQLite.

> **Demo project.** The salon "Demo Beauty" is made up.

## What it does

For clients:
- `/book` - choose a service, master, date and free time, then name and phone (with the "share contact" button)
- `/my` - your bookings, you can cancel them there
- reminder 2 hours before the visit
- you can't book a time that is already taken, Sundays, or the past

For the admin:
- a message about every new booking and every cancel
- `/today` - all bookings for today with names and phones, any of them can be cancelled (the client gets a message)

Bookings are saved in SQLite (`salon.db`). A slot can't be taken twice even if two people confirm at the same moment (unique key in the table).

Services, prices, masters and working hours are at the top of `data.py`.

## Run

Create a bot in [@BotFather](https://t.me/BotFather), copy `.env.example` to `.env` and put the token and your telegram id there (you can get it from @userinfobot).

```
pip install -r requirements.txt
python bot.py
```

Or with Docker:

```
docker build -t salon-bot .
docker run -d --env-file .env -v salon-data:/app/data salon-bot
```

Tests: `python test_data.py`

## What is not done yet

- [ ] hosting 24/7 (now it works while `bot.py` is running)
- [ ] days off and holidays for each master

## Files

| File | |
|---|---|
| `bot.py` | start, menu, reminders |
| `handlers.py` | booking steps, `/my`, `/today` |
| `keyboards.py` | buttons |
| `data.py` | services, masters, free time, database |
| `config.py` | token and admin id from `.env` |

---

Telegram-бот для запису в салон краси: послуга, майстер, дата, час, контакт. Нагадування за 2 години, скасування запису, адміну приходять нові записи і список на сьогодні. Демо-проєкт, салон вигаданий.
