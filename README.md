# beauty-salon-bot

Telegram bot for booking in a beauty salon (haircut, manicure). python, aiogram 3, sqlite.

Client picks service, master, date and free time, then name and phone (theres a share contact button). /my shows your bookings and you can cancel them there, 2 hours before the visit the bot sends a reminder. You cant book time thats taken, sundays or the past.
Admin gets a message about every new booking and cancel, /today shows all bookings for today with phones and any of them can be cancelled (client gets a message).

Same slot cant be booked twice even if two people press confirm at the same moment, there is a unique key in the table.

Services, prices, masters and working hours are at the top of data.py

To run make a bot in @BotFather, copy .env.example to .env and put the token and your telegram id there (@userinfobot shows it)

```
pip install -r requirements.txt
python bot.py
```

or docker

```
docker build -t salon-bot .
docker run -d --env-file .env -v salon-data:/app/data salon-bot
```

tests: `python test_data.py`

TODO: hosting 24/7, days off for each master
