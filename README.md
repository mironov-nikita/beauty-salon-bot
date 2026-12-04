# beauty-salon-bot

Telegram bot for booking appointments in a beauty salon (haircuts, manicure). Python + aiogram 3.

> **Demo project.** The salon "Demo Beauty" is made up. Work in progress.

## What it does

- choose a service -> master -> date -> free time
- name and phone (with the "share contact" button)
- confirmation for the client and a message to the admin
- `/my` - your bookings
- you can't book a time that is already taken, Sundays, or the past

## What is not done yet

- [ ] database (now bookings are kept in memory and disappear after restart)
- [ ] reminders before the visit
- [ ] admin commands: bookings for today, cancel a booking
- [ ] hosting 24/7

## Run

```
pip install -r requirements.txt
```

Create a bot in [@BotFather](https://t.me/BotFather), copy `.env.example` to `.env` and put the token there. Then

```
python bot.py
```

## Files

| File | |
|---|---|
| `bot.py` | start the bot |
| `handlers.py` | booking steps |
| `keyboards.py` | buttons |
| `data.py` | services, masters, free time, bookings |
| `config.py` | token and admin id from `.env` |

---

Telegram-бот для запису в салон краси: послуга, майстер, дата, час, контакт. Адміну приходить повідомлення про новий запис. Демо-проєкт, салон вигаданий.
