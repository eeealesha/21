"""Проверки выдаваемых материалов без установки пакетов и запуска генераторов."""

import csv
import re
import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def project(number):
    return ROOT / f"DA{number}_med"


def rows(number, filename, delimiter=","):
    path = project(number) / "datasets" / filename
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


class CourseTests(unittest.TestCase):
    def test_standalone_links(self):
        for number in range(1, 9):
            folder = project(number)
            self.assertTrue((folder / "readme.md").is_file())
            self.assertTrue((folder / "check_list.md").is_file())
            for page in folder.rglob("*.md"):
                for href in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                    url = urlsplit(href)
                    if url.scheme or url.netloc:
                        continue
                    with self.subTest(page=page.relative_to(ROOT), link=href):
                        path = Path(unquote(url.path))
                        self.assertFalse(path.is_absolute())
                        dest = (page.parent / path).resolve() if url.path else page
                        self.assertIn(folder, dest.parents)
                        self.assertTrue(dest.is_file())
                        if url.fragment:
                            headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                            anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                       for h in headings}
                            self.assertIn(unquote(url.fragment), anchors)

    def test_management_projects(self):
        for number in range(1, 4):
            name = f"dataset_v{number}.csv"
            folder = project(number)
            self.assertEqual((folder / "datasets" / name).read_bytes(),
                             (ROOT / "shared_dataset" / name).read_bytes())
            data = rows(number, name)
            dictionary = (folder / "materials/data_dictionary.md").read_text(encoding="utf-8")
            for column in data[0]:
                self.assertIn(column, dictionary)
            if number > 1:
                self.assertTrue(all(float(r["echo_avg_age_years"]) >= 0 for r in data))
            workshop = (folder / "workshop.md").read_text(encoding="utf-8")
            minutes = re.findall(r"^## .+?\((\d+) мин\)", workshop, re.M)
            self.assertEqual(sum(map(int, minutes)), 60)

    def test_raw_export(self):
        data = rows(4, "raw_clinic_data.csv", ";")
        self.assertTrue(any(not r["Возраст"] for r in data))
        self.assertLess(len({tuple(r.values()) for r in data}), len(data))
        cancelled = [r for r in data if r["Статус_визита"].lower().startswith("отмен")]
        self.assertTrue(cancelled)
        self.assertTrue(all(float(r["Выручка_руб"]) == 0 for r in cancelled))

    def test_sqlite(self):
        path = project(5) / "datasets/clinic.db"
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            records = db.execute("""
                SELECT appointment_date, hire_date, status, revenue, booked_price
                FROM appointments JOIN doctors USING (doctor_id)
            """).fetchall()
        self.assertEqual({r[2] for r in records}, {"Отменён", "Проведён"})
        for visit, hire, status, revenue, price in records:
            self.assertGreaterEqual(date.fromisoformat(visit), date.fromisoformat(hire))
            self.assertEqual(revenue, 0 if status == "Отменён" else price)

    def check_outcomes(self, data):
        self.assertEqual({r["status"] for r in data}, {"Отменён", "Проведён"})
        for row in data:
            if row["status"] == "Отменён":
                self.assertEqual(float(row["revenue"]), 0)
            else:
                self.assertGreater(float(row["revenue"]), 0)

    def test_clinic_visits(self):
        for number in (6, 7):
            staff = {r["doctor_id"]: r for r in rows(number, "clinic_staff.csv")}
            visits = rows(number, "clinic_visits.csv")
            self.check_outcomes(visits)
            patients = {}
            for row in visits:
                doctor = staff[row["doctor_id"]]
                day = date.fromisoformat(row["visit_date"])
                self.assertGreaterEqual(day, date.fromisoformat(doctor["hire_date"]))
                self.assertEqual(row["specialty"], doctor["specialty"])
                if number == 7 and row["specialty"] == "Стоматология":
                    self.assertGreaterEqual(day, date(2024, 7, 1))
                for field in ("patient_name", "gender", "age", "district"):
                    if row[field]:
                        key = row["patient_id"], field
                        self.assertEqual(patients.setdefault(key, row[field]), row[field])

    def test_experiments(self):
        aa = rows(8, "aa_test_data.csv")
        ab = rows(8, "ab_test_data.csv")
        for field in ("patient_id", "visit_id"):
            ids = [r[field] for r in aa + ab]
            self.assertTrue(all(ids))
            self.assertEqual(len(set(ids)), len(ids))
        self.assertLess(max(r["visit_date"] for r in aa), min(r["visit_date"] for r in ab))
        for data, sizes in [(aa, {"AA_1": 300, "AA_2": 300}), (ab, {"A": 400, "B": 400})]:
            self.assertEqual(Counter(r["group"] for r in data), sizes)
            for group in sizes:
                self.check_outcomes([r for r in data if r["group"] == group])


if __name__ == "__main__":
    unittest.main()
