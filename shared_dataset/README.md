# Данные управленческого блока для организаторов

Участники получают готовые CSV и словари в своих проектах. Python для DA1–DA3 не требуется.

| Проект | Данные для выдачи | Описание |
|---|---|---|
| DA1_med | [dataset_v1.csv](../DA1_med/datasets/dataset_v1.csv) | [Словарь](../DA1_med/materials/data_dictionary.md) |
| DA2_med | [dataset_v2.csv](../DA2_med/datasets/dataset_v2.csv) | [Словарь](../DA2_med/materials/data_dictionary.md) |
| DA3_med | [dataset_v3.csv](../DA3_med/datasets/dataset_v3.csv) | [Словарь](../DA3_med/materials/data_dictionary.md) |

При раздельной загрузке перенесите содержимое каждой папки проекта вместе с `datasets/` и `materials/`. [Методический ключ](data_dictionary.md) содержит решения аудита и остаётся у организаторов.

## Воспроизведение

Из корня общего репозитория выполните `python3 shared_dataset/create_datasets.py --sync`, только если требуется пересборка. Эта команда перезапишет три CSV в shared_dataset и их копии в проектах. Без флага `--sync` пересоздаются только файлы рядом со скриптом. Генератор использует seed 42. При изменениях сверяйте также агрегаты DA2 и базовые показатели DA3.
