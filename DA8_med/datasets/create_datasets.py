#!/usr/bin/env python3
"""
DA8_med. Служебный генератор учебных данных для A/B-теста.
Готовые CSV приложены к проекту. Запуск перезаписывает их.
Клиника «Здоровье+» — тест SMS-напоминаний
"""
import random
import os
import math
import csv
from datetime import date, timedelta

random.seed(42)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

DISTRICTS = ["Центральный","Северный","Южный","Западный","Восточный","Замоскворечье"]
SPECIALTIES = ["Терапия","Хирургия","Неврология","Кардиология","Педиатрия"]

AB_START = date(2024, 1, 1)
AA_START = date(2023, 7, 3)
# Одинаковая продолжительность двух независимых периодов.
DAYS = (date(2024, 6, 30) - AB_START).days

VISIT_COLS = [
    "visit_id","patient_id","group","visit_date","specialty",
    "age","district","status","revenue","is_repeat",
]


def revenue_for(specialty: str) -> float:
    """Выручка по направлению — разные распределения → смесь делает данные нелогнормальными."""
    if specialty == "Терапия":
        r = random.gauss(2000, 400)
    elif specialty == "Хирургия":
        r = math.exp(random.gauss(9.5, 0.35))  # логнормальное
    elif specialty == "Неврология":
        r = random.gauss(4500, 700)
    elif specialty == "Кардиология":
        r = random.gauss(5500, 900)
    else:  # Педиатрия
        r = random.gauss(1800, 350)
    return round(max(300.0, r), 2)


def make_row(person_id: int, group: str,
             start: date, cancel_rate: float, repeat_rate: float) -> dict:
    specialty = random.choice(SPECIALTIES)
    status = "Отменён" if random.random() < cancel_rate else "Проведён"
    rev = revenue_for(specialty) if status == "Проведён" else 0.0
    return {
        "visit_id":   person_id,
        "patient_id": person_id,
        "group":      group,
        "visit_date": (start + timedelta(days=random.randint(0, DAYS))).isoformat(),
        "specialty":  specialty,
        "age":        random.randint(18, 80),
        "district":   random.choice(DISTRICTS),
        "status":     status,
        "revenue":    rev,
        "is_repeat":  1 if random.random() < repeat_rate else 0,
    }


def make_sample(start, first_id, group_size, groups):
    """Одна запись на человека. ID присваиваем после разделения на группы."""
    rows = []
    for group, cancel_rate, repeat_rate in groups:
        for _ in range(group_size):
            person_id = first_id + len(rows)
            rows.append(make_row(person_id, group, start, cancel_rate, repeat_rate))
    return rows


# Учебные сценарии. Параметры симуляции не задают фактических p-value.
ab_rows = make_sample(AB_START, 1, 400, [("A", 0.25, 0.30), ("B", 0.14, 0.35)])

# Инъекция 5 выбросов revenue в группе A (у проведённых визитов)
conducted_a = [r for r in ab_rows if r["group"] == "A" and r["status"] == "Проведён"]
outlier_indices = random.sample(range(len(conducted_a)), 5)
for idx in outlier_indices:
    conducted_a[idx]["revenue"] = round(random.uniform(55000, 85000), 2)

# Пропуски: 10 в age, 8 в district
for i in random.sample(range(len(ab_rows)), 10):
    ab_rows[i]["age"] = ""
for i in random.sample(range(len(ab_rows)), 8):
    ab_rows[i]["district"] = ""

aa_rows = make_sample(AA_START, 1 + len(ab_rows), 300, [("AA_1", 0.20, 0.32), ("AA_2", 0.20, 0.32)])

all_rows = ab_rows + aa_rows
for column in ("patient_id", "visit_id"):
    if len({row[column] for row in all_rows}) != len(all_rows):
        raise ValueError(f"Повторяющийся {column} в учебной выборке")
if max(row["visit_date"] for row in aa_rows) >= min(row["visit_date"] for row in ab_rows):
    raise ValueError("Период A/A должен предшествовать A/B")

for filename, rows in [("ab_test_data.csv", ab_rows), ("aa_test_data.csv", aa_rows)]:
    with open(os.path.join(SCRIPT_DIR, filename), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=VISIT_COLS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{filename}: {len(rows)} строк")
