# Лабораторна робота № 9. Веб-додаток «Система управління проектами» (Flask)

Варіант 13. Додаток дозволяє створювати проєкти, додавати до них завдання з дедлайном, позначати завдання виконаними (і повертати назад), видаляти завдання та проєкти. Дані зберігаються в SQLite.

## Запуск

```
pip install -r requirements.txt
python src/project_manager/app.py
```

Після запуску відкрийте http://127.0.0.1:5000/.

## Тести

```
python -m unittest discover tests
```

## Структура

```
src/project_manager/app.py            маршрути та робота з базою
src/project_manager/templates/index.html   шаблон головної сторінки
tests/test_app.py                     тести через test_client
```
