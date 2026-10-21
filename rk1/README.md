# РК 1 — HTTP-клиент и EDA SQL-инъекций

## Установка

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

## 1. Загрузка данных

python client.py

Появится `sql_injections_merged.csv`.

## 2. EDA

jupyter notebook eda.ipynb

Выполнить Run All. Ноутбук содержит 12 пунктов анализа и печатает вывод после каждого.