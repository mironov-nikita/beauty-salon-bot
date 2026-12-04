# salon data and bookings
# everything is stored in memory for now, so bookings disappear after restart (TODO: database)
from datetime import date, datetime, time, timedelta

SALON_NAME = "Demo Beauty"

SERVICES = {
    "haircut_women": {"name": "Жіноча стрижка", "price": 600, "minutes": 60},
    "haircut_men": {"name": "Чоловіча стрижка", "price": 400, "minutes": 60},
    "manicure": {"name": "Манікюр", "price": 500, "minutes": 60},
}

MASTERS = {
    "olena": {"name": "Олена", "services": ["haircut_women", "haircut_men"]},
    "andrii": {"name": "Андрій", "services": ["haircut_men"]},
    "iryna": {"name": "Ірина", "services": ["manicure"]},
}

WORK_START = 10  # 10:00
WORK_END = 19    # last slot starts at 18:00
DAYS_AHEAD = 7
DAY_OFF = 6      # sunday (monday = 0)

# (master_id, date, hour) -> booking
bookings = {}


def masters_for(service_id):
    return {m_id: m for m_id, m in MASTERS.items() if service_id in m["services"]}


def available_dates(today=None):
    today = today or date.today()
    days = []
    for i in range(DAYS_AHEAD):
        day = today + timedelta(days=i)
        if day.weekday() != DAY_OFF:
            days.append(day)
    return days


def free_hours(master_id, day, now=None):
    now = now or datetime.now()
    hours = []
    for hour in range(WORK_START, WORK_END):
        if (master_id, day, hour) in bookings:
            continue
        # can't book the past (and leave at least an hour before the visit)
        if datetime.combine(day, time(hour)) < now + timedelta(hours=1):
            continue
        hours.append(hour)
    return hours


def book(master_id, day, hour, service_id, client_name, phone, user_id):
    # returns False if somebody took this slot while the user was choosing
    key = (master_id, day, hour)
    if key in bookings:
        return False
    bookings[key] = {
        "service": service_id,
        "name": client_name,
        "phone": phone,
        "user_id": user_id,
    }
    return True


def user_bookings(user_id):
    result = []
    for (master_id, day, hour), b in sorted(bookings.items(), key=lambda x: (x[0][1], x[0][2])):
        if b["user_id"] == user_id:
            result.append((master_id, day, hour, b))
    return result
