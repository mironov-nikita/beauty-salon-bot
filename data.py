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
    unique (master, day, hour)
)""")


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


def book(m, d, h, s, name, phone, user_id):
    try:
        with db:
            db.execute(
                "insert into bookings (master, day, hour, service, name, phone, user_id) values (?,?,?,?,?,?,?)",
                (m, d.isoformat(), h, s, name, phone, user_id),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def rows(q, args):
    res = []
    for id, m, d, h, s, name, phone in db.execute(q, args):
        res.append({"id": id, "master": m, "day": date.fromisoformat(d), "hour": h,
                    "service": s, "name": name, "phone": phone})
    return res


def user_bookings(user_id, today=None):
    today = today or date.today()
    return rows(
        "select id, master, day, hour, service, name, phone from bookings "
        "where user_id=? and day>=? order by day, hour",
        (user_id, today.isoformat()),
    )


def day_bookings(d):
    return rows(
        "select id, master, day, hour, service, name, phone from bookings where day=? order by hour, master",
        (d.isoformat(),),
    )


def cancel_booking(id, user_id):
    with db:
        cur = db.execute("delete from bookings where id=? and user_id=?", (id, user_id))
    return cur.rowcount > 0
