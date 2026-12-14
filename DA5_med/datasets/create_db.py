"""Служебная сборка DA5_med. Участники используют готовый clinic.db."""
import sqlite3
import tempfile
import random
import os
from datetime import date, timedelta

random.seed(42)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clinic.db")

work = tempfile.TemporaryDirectory(dir=os.path.dirname(DB_PATH))
build_path = os.path.join(work.name, "clinic.db")
conn = sqlite3.connect(build_path)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

# ── Schema ────────────────────────────────────────────────────────────

cur.executescript("""
CREATE TABLE specialties (
    specialty_id   INTEGER PRIMARY KEY,
    specialty_name TEXT NOT NULL
);

CREATE TABLE branches (
    branch_id   INTEGER PRIMARY KEY,
    branch_name TEXT NOT NULL,
    city        TEXT NOT NULL
);

CREATE TABLE patients (
    patient_id  INTEGER PRIMARY KEY,
    first_name  TEXT NOT NULL,
    last_name   TEXT NOT NULL,
    birth_date  TEXT NOT NULL,
    gender      TEXT NOT NULL,
    district    TEXT NOT NULL
);

CREATE TABLE doctors (
    doctor_id    INTEGER PRIMARY KEY,
    first_name   TEXT NOT NULL,
    last_name    TEXT NOT NULL,
    specialty_id INTEGER NOT NULL REFERENCES specialties(specialty_id),
    hire_date    TEXT NOT NULL,
    branch_id    INTEGER NOT NULL REFERENCES branches(branch_id)
);

CREATE TABLE services (
    service_id   INTEGER PRIMARY KEY,
    service_name TEXT NOT NULL,
    base_price   REAL NOT NULL,
    specialty_id INTEGER NOT NULL REFERENCES specialties(specialty_id)
);

CREATE TABLE appointments (
    appointment_id    INTEGER PRIMARY KEY,
    patient_id        INTEGER NOT NULL REFERENCES patients(patient_id),
    doctor_id         INTEGER NOT NULL REFERENCES doctors(doctor_id),
    appointment_date  TEXT NOT NULL,
    status            TEXT NOT NULL CHECK(status IN ('Проведён','Отменён')),
    booked_price      REAL NOT NULL CHECK(booked_price > 0),
    revenue           REAL NOT NULL CHECK(revenue = CASE WHEN status='Проведён' THEN booked_price ELSE 0 END),
    wait_time_minutes INTEGER NOT NULL,
    service_id        INTEGER NOT NULL REFERENCES services(service_id)
);
""")

# ── Reference data ────────────────────────────────────────────────────

SPECIALTIES = [
    (1, "Терапия"),
    (2, "Хирургия"),
    (3, "Неврология"),
    (4, "Кардиология"),
    (5, "Педиатрия"),
    (6, "Стоматология"),
]
cur.executemany("INSERT INTO specialties VALUES (?,?)", SPECIALTIES)

BRANCHES = [
    (1, "Клиника «Центр»", "Москва"),
    (2, "Клиника «Запад»",  "Москва"),
    (3, "Клиника «Север»",  "Санкт-Петербург"),
    (4, "Клиника «Юг»",     "Казань"),
]
cur.executemany("INSERT INTO branches VALUES (?,?,?)", BRANCHES)

# 3 services per specialty; last 3 (IDs 16,17,18) are intentionally never assigned
SERVICES = [
    (1,  "Первичный приём терапевта",       1500.0, 1),
    (2,  "Повторный приём терапевта",        1200.0, 1),
    (3,  "Выписка направлений и справок",   900.0,  1),
    (4,  "Плановая операция",               12000.0, 2),
    (5,  "Экстренная операция",             18000.0, 2),
    (6,  "Послеоперационный осмотр",        3000.0,  2),
    (7,  "Первичный приём невролога",        3500.0, 3),
    (8,  "ЭЭГ (электроэнцефалография)",     4200.0, 3),
    (9,  "Лечебный массаж (курс)",          5500.0, 3),
    (10, "ЭКГ и консультация кардиолога",   3800.0, 4),
    (11, "Суточное мониторирование (Холтер)", 6500.0, 4),
    (12, "Нагрузочный тест (велоэргометрия)", 5200.0, 4),
    (13, "Приём педиатра",                  1400.0, 5),
    (14, "Профилактический осмотр ребёнка", 1800.0, 5),
    (15, "Вакцинация",                      1100.0, 5),
    (16, "Профессиональная чистка зубов",   3500.0, 6),  # never assigned
    (17, "Отбеливание зубов",               7800.0, 6),  # never assigned
    (18, "Имплантация зуба",               45000.0, 6),  # never assigned
]
cur.executemany("INSERT INTO services VALUES (?,?,?,?)", SERVICES)

# ── Patients ──────────────────────────────────────────────────────────

M_LAST = ["Иванов","Петров","Сидоров","Смирнов","Козлов","Новиков","Морозов",
           "Попов","Лебедев","Ковалёв","Орлов","Волков","Соколов","Зайцев",
           "Павлов","Семёнов","Голубев","Виноградов","Богданов","Воробьёв"]
F_LAST  = ["Иванова","Петрова","Сидорова","Смирнова","Козлова","Новикова","Морозова",
           "Попова","Лебедева","Ковалёва","Орлова","Волкова","Соколова","Зайцева",
           "Павлова","Семёнова","Голубева","Виноградова","Богданова","Воробьёва"]
M_FIRST = ["Александр","Дмитрий","Михаил","Андрей","Сергей","Алексей","Иван",
           "Артём","Николай","Евгений","Павел","Владимир","Максим","Роман","Кирилл"]
F_FIRST = ["Анна","Мария","Елена","Ольга","Наталья","Екатерина","Татьяна",
           "Ирина","Светлана","Юлия","Виктория","Ксения","Дарья","Алина","Валерия"]
DISTRICTS = ["Центральный","Северный","Южный","Западный","Восточный","Замоскворечье"]

START_BIRTH = date(1950, 1, 1)
END_BIRTH   = date(2003, 12, 31)
BIRTH_RANGE = (END_BIRTH - START_BIRTH).days

patients = []
for pid in range(1, 251):
    gender = random.choice(["М", "Ж"])
    if gender == "М":
        fn = random.choice(M_FIRST)
        ln = random.choice(M_LAST)
    else:
        fn = random.choice(F_FIRST)
        ln = random.choice(F_LAST)
    bd = START_BIRTH + timedelta(days=random.randint(0, BIRTH_RANGE))
    if pid % 5 == 0:
        bd = date(2008, 1, 1) + timedelta(days=random.randint(0, 365 * 8))
    dist = random.choice(DISTRICTS)
    # Ensure at least 30 patients in 'Центральный' for Task 1
    if pid <= 30:
        dist = "Центральный"
    patients.append((pid, fn, ln, bd.isoformat(), gender, dist))

cur.executemany("INSERT INTO patients VALUES (?,?,?,?,?,?)", patients)

# ── Doctors ───────────────────────────────────────────────────────────
# 24 doctors, 4 per specialty; doctors 23 and 24 will get 0 appointments

START_HIRE = date(2015, 1, 1)
HIRE_RANGE = (date(2023, 12, 31) - START_HIRE).days

doctors = []
for did in range(1, 25):
    spec_id = ((did - 1) % 6) + 1
    branch_id = random.randint(1, 4)
    fn = random.choice(M_FIRST)
    ln = random.choice(M_LAST)
    hd = START_HIRE + timedelta(days=random.randint(0, HIRE_RANGE))
    # Ensure some doctors hired after 2020-01-01 for Task 1
    if did <= 8:
        hd = date(2020, 1, 1) + timedelta(days=random.randint(0, (date(2023,12,31)-date(2020,1,1)).days))
    doctors.append((did, fn, ln, spec_id, hd.isoformat(), branch_id))

cur.executemany("INSERT INTO doctors VALUES (?,?,?,?,?,?)", doctors)

# ── Appointments ──────────────────────────────────────────────────────
# Doctors 23 and 24 excluded → 0 appointments
# Services 16, 17, 18 excluded → 0 assignments
# Available doctors: 1–22
# Available services: 1–15 (filtered by specialty)

START_APT = date(2022, 1, 1)
END_APT   = date(2024, 6, 30)

SPECIALTY_SERVICES = {
    1: [1, 2, 3],
    2: [4, 5, 6],
    3: [7, 8, 9],
    4: [10, 11, 12],
    5: [13, 14, 15],
    6: [],  # Dentistry services intentionally not assigned
}

# Map doctor_id → specialty_id
doc_spec = {d[0]: d[3] for d in doctors}

# Eligible doctors: IDs 1–22, excluding dentists (specialty 6 → no services)
eligible_docs = [d[0] for d in doctors if d[0] <= 22 and SPECIALTY_SERVICES.get(d[3], [])]

hire_dates = {d[0]: date.fromisoformat(d[4]) for d in doctors}
prices = {s[0]: s[2] for s in SERVICES}
patient_pools = {
    is_child: [p[0] for p in patients if (p[0] % 5 == 0) == is_child]
    for is_child in (True, False)
}
doctors_by_age = {
    is_child: [did for did in eligible_docs if (doc_spec[did] == 5) == is_child]
    for is_child in (True, False)
}


def add_record(pid, did, service_id, when, status, price, wait):
    if when < hire_dates[did]:
        raise ValueError("Запись до найма врача")
    completed = status == "Проведён"
    cur.execute("""
        INSERT INTO appointments
          (patient_id, doctor_id, appointment_date, status, booked_price,
           revenue, wait_time_minutes, service_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (pid, did, when.isoformat(), status, price, price if completed else 0,
          wait if completed else 0, service_id))


# Задание 6.5. Три пациента с известным интервалом более 90 дней.
for pid in (1, 2, 3):
    for delta in (0, 100, 130):
        did = 1
        when = max(START_APT, hire_dates[did]) + timedelta(days=delta)
        add_record(pid, did, 1, when, "Проведён", prices[1], random.randint(15, 50))

for pid in range(4, 251):
    visits = random.randint(3, 6) if pid <= 50 else random.randint(0, 2)
    for _ in range(visits):
        did = random.choice(doctors_by_age[pid % 5 == 0])
        service_id = random.choice(SPECIALTY_SERVICES[doc_spec[did]])
        start = max(START_APT, hire_dates[did])
        when = start + timedelta(days=random.randint(0, (END_APT - start).days))
        status = "Проведён" if random.random() < 0.82 else "Отменён"
        # Целые рубли исключают расхождения в значении RANK из-за двоичной арифметики.
        price = round(prices[service_id] * random.uniform(0.85, 1.20))
        add_record(pid, did, service_id, when, status, price, random.randint(10, 90))

# Задание 6.2. Выравниваем суммы двух лидеров только по проведённым приёмам.
first, second = cur.execute("""
    SELECT doctor_id, SUM(revenue) AS total
    FROM appointments JOIN doctors USING(doctor_id)
    WHERE specialty_id = 4 AND status = 'Проведён'
    GROUP BY doctor_id ORDER BY total DESC, doctor_id LIMIT 2
""").fetchall()
difference = int(first[1] - second[1])
if difference:
    count = max(1, round(difference / prices[10]))
    unit, extra = divmod(difference, count)
    for i in range(count):
        pid = patient_pools[False][i + 4]
        add_record(pid, second[0], 10, END_APT - timedelta(days=i),
                   "Проведён", unit + (i < extra), 20)

if cur.execute("PRAGMA foreign_key_check").fetchall():
    raise ValueError("Нарушение внешнего ключа")
conn.commit()

# ── Summary ───────────────────────────────────────────────────────────

def count(table):
    return cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


print(f"  specialties:  {count('specialties')} строк")
print(f"  branches:     {count('branches')} строк")
print(f"  services:     {count('services')} строк  (услуги 16–18 без приёмов)")
print(f"  patients:     {count('patients')} строк")
print(f"  doctors:      {count('doctors')} строк  (врачи 23–24 без приёмов)")
print(f"  appointments: {count('appointments')} строк")

conn.close()
os.replace(build_path, DB_PATH)
work.cleanup()
print(f"База данных успешно создана: {DB_PATH}")
