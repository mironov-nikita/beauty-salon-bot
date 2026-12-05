import os
import tempfile
from datetime import date, datetime

os.chdir(tempfile.mkdtemp())
import data

mon = date(2026, 12, 7)


def test_dates():
    d = data.available_dates(mon)
    assert len(d) == 6 and all(x.weekday() != 6 for x in d)


def test_book():
    now = datetime(2026, 12, 7, 12, 30)
    assert data.free_hours("olena", mon, now) == [14, 15, 16, 17, 18]
    assert data.book("olena", mon, 16, "haircut_women", "a", "1", 1, now)
    assert not data.book("olena", mon, 16, "haircut_men", "b", "2", 2, now)
    assert 16 not in data.free_hours("olena", mon, now)
    assert 16 in data.free_hours("andrii", mon, now)


def test_cancel():
    now = datetime(2026, 12, 7, 9, 0)
    data.book("iryna", mon, 11, "manicure", "c", "3", 3, now)
    b = data.user_bookings(3, mon)[0]
    assert data.cancel_booking(b["id"], 4) is None
    assert data.cancel_booking(b["id"], 3)["name"] == "c"
    assert data.user_bookings(3, mon) == []


def test_reminders():
    data.book("andrii", mon, 15, "haircut_men", "d", "4", 5, datetime(2026, 12, 6, 20, 0))
    data.book("andrii", mon, 12, "haircut_men", "e", "5", 6, datetime(2026, 12, 7, 10, 30))
    assert [b["name"] for b in data.due_reminders(datetime(2026, 12, 7, 12, 0))] == []
    due = data.due_reminders(datetime(2026, 12, 7, 13, 5))
    assert [b["name"] for b in due] == ["d"]
    data.mark_reminded(due[0]["id"])
    assert data.due_reminders(datetime(2026, 12, 7, 13, 6)) == []


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
