import sqlite3
from datetime import date, datetime, time, timedelta

SALON_NAME = "Demo Beauty"

SERVICES = {
    "haircut_women": {"name": "Жіноча стрижка", "price": 600},
    "haircut_men": {"name": "Чоловіча стрижка", "price": 400},
    "manicure": {"name": "Манікюр", "price": 500},
}

MASTERS = {
    "olena": {"name": "Олена", "services": ["haircut_women", "haircut_men"]},
    "andrii": {"name": "Андрій", "services": ["haircut_men"]},
    "iryna": {"name": "Ірина", "services": ["manicure"]},
}

WORK_START = 10
WORK_END = 19
DAYS_AHEAD = 7
DAY_OFF = 6

db = sqlite3.connect("salon.db")
db.execute("""
create table if not exists bookings (
    id integer primary key,
    master text, day text, hour integer,
    service text, name text, phone text, user_id integer,
    reminded integer default 0,
    unique (master, day, hour)
)""")
try:
    db.execute("alter table bookings add column reminded integer default 0")
except sqlite3.OperationalError:
    pass

COLS = "id, master, day, hour, service, name, phone, user_id"


def masters_for(s):
    return {k: m for k, m in MASTERS.items() if s in m["services"]}


def available_dates(today=None):
    today = today or date.today()
    res = []
    for i in range(DAYS_AHEAD):
        d = today + timedelta(days=i)
        if d.weekday() != DAY_OFF:
            res.append(d)
    return res


def free_hours(m, d, now=None):
    now = now or datetime.now()
    busy = {h for h, in db.execute("select hour from bookings where master=? and day=?", (m, d.isoformat()))}
    res = []
    for h in range(WORK_START, WORK_END):
        if h not in busy and datetime.combine(d, time(h)) >= now + timedelta(hours=1):
            res.append(h)
    return res


def book(m, d, h, s, name, phone, user_id, now=None):
    now = now or datetime.now()
    soon = datetime.combine(d, time(h)) <= now + timedelta(hours=2)
    try:
        with db:
            db.execute(
                "insert into bookings (master, day, hour, service, name, phone, user_id, reminded) "
                "values (?,?,?,?,?,?,?,?)",
                (m, d.isoformat(), h, s, name, phone, user_id, int(soon)),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def rows(q, args):
    res = []
    for id, m, d, h, s, name, phone, user_id in db.execute(q, args):
        res.append({"id": id, "master": m, "day": date.fromisoformat(d), "hour": h,
                    "service": s, "name": name, "phone": phone, "user_id": user_id})
    return res


def user_bookings(user_id, today=None):
    today = today or date.today()
    return rows(
        f"select {COLS} from bookings where user_id=? and day>=? order by day, hour",
        (user_id, today.isoformat()),
    )


def day_bookings(d):
    return rows(
        f"select {COLS} from bookings where day=? order by hour, master",
        (d.isoformat(),),
    )


def cancel_booking(id, user_id=None):
    b = rows(f"select {COLS} from bookings where id=?", (id,))
    if not b or (user_id is not None and b[0]["user_id"] != user_id):
        return None
    with db:
        db.execute("delete from bookings where id=?", (id,))
    return b[0]


def due_reminders(now=None, before=timedelta(hours=2)):
    now = now or datetime.now()
    days = (now.date().isoformat(), (now.date() + timedelta(days=1)).isoformat())
    res = []
    for b in rows(f"select {COLS} from bookings where reminded=0 and day in (?, ?)", days):
        t = datetime.combine(b["day"], time(b["hour"]))
        if now < t <= now + before:
            res.append(b)
    return res


def mark_reminded(id):
    with db:
        db.execute("update bookings set reminded=1 where id=?", (id,))
