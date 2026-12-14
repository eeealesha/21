-- DA5_med. Пример оформления пяти запросов в одном файле.
-- Запросы выполняются на datasets/clinic.db и показывают другие срезы.
-- Условия своего задания возьми из readme.md.

-- Вопрос 1:
SELECT patient_id, first_name, last_name
FROM patients
WHERE gender = 'Ж'
ORDER BY first_name, patient_id;

-- Вопрос 2:
SELECT appointment_id, appointment_date, booked_price
FROM appointments
WHERE status = 'Проведён'
  AND wait_time_minutes < 20;

-- Вопрос 3:
SELECT DISTINCT district AS район
FROM patients;

-- Вопрос 4:
SELECT service_id, service_name, base_price
FROM services
ORDER BY base_price DESC, service_id
LIMIT 3;

-- Вопрос 5:
SELECT appointment_id, appointment_date
FROM appointments
WHERE appointment_date < '2022-05-01'
ORDER BY appointment_date, appointment_id;
