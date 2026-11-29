"""
Скрипт сборки базы данных retail_db.
Загружает все CSV из data/raw/ в MySQL с учетом особенностей данных (sep=';', очистка от $ и %).

Запуск:
    python src/build_db.py
"""

import os
import glob
import pandas as pd
from sqlalchemy import create_engine, text

# --- НАСТРОЙКИ ПОДКЛЮЧЕНИЯ ---
# Если используешь XAMPP/phpMyAdmin, пароль обычно пустой
DB_USER = 'root'
DB_PASSWORD = ''
DB_HOST = 'localhost'
DB_PORT = '3306'
DB_NAME = 'retail_db'

DATA_DIR = 'data/raw'

# 1. Подключение к серверу MySQL
server_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/"
server_engine = create_engine(server_url)

# 2. Создаём базу данных
with server_engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4"))
    print(f"✅ База данных '{DB_NAME}' готова")

# 3. Подключаемся к базе
db_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(db_url)

# 4. Функция для очистки данных (убираем $, %, меняем запятые на точки)
def clean_dataframe(df):
    cols_to_clean = ['Unit Price', 'Sales', 'Cost', 'Profit', 'Refund Amount', 'List Price', 'Unit Cost']
    for col in df.columns:
        if col in cols_to_clean:
            df[col] = df[col].astype(str).str.replace('$', '', regex=False).str.replace(',', '.', regex=False)
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    if 'Discount' in df.columns:
        df['Discount'] = df['Discount'].astype(str).str.replace('%', '', regex=False).str.replace(',', '.', regex=False)
        df['Discount'] = pd.to_numeric(df['Discount'], errors='coerce') / 100
        
    # Приводим колонки к snake_case
    df.columns = [c.lower().replace(' ', '_').replace('-', '_') for c in df.columns]
    return df

# 5. Находим все CSV в папке
csv_files = glob.glob(os.path.join(DATA_DIR, '*.csv'))
print(f"🔍 Найдено {len(csv_files)} CSV-файлов:\n")

# 6. Загружаем каждую таблицу
for file_path in csv_files:
    file_name = os.path.basename(file_path)
    
    # Жестко задаем имена таблиц, чтобы они совпадали с SQL-запросами
    if 'Orders' in file_name: table_name = 'orders'
    elif 'Customers' in file_name: table_name = 'customers'
    elif 'Products' in file_name: table_name = 'products'
    elif 'Stores' in file_name: table_name = 'stores'
    elif 'Returns' in file_name: table_name = 'returns'
    elif 'Calendar' in file_name: table_name = 'calendar'
    else: continue
    
    print(f"📂 Загружаю '{file_name}' → таблица '{table_name}'...")
    
    try:
        # Читаем CSV с правильными параметрами для твоих данных
        df = pd.read_csv(file_path, sep=';', decimal=',', encoding='utf-8')
        
        # Чистим данные
        df = clean_dataframe(df)
        
        # Загружаем в MySQL
        df.to_sql(table_name, engine, if_exists='replace', index=False, chunksize=5000)
        print(f"   ✅ {len(df):,} строк, {len(df.columns)} колонок\n")
        
    except Exception as e:
        print(f"   ❌ Ошибка: {e}\n")

# 7. Проверка
print("\n" + "="*50)
print("🔍 ПРОВЕРКА ТАБЛИЦ В БАЗЕ:")
print("="*50)
with engine.connect() as conn:
    result = conn.execute(text("SHOW TABLES"))
    tables = [row[0] for row in result]
    for table in tables:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        print(f"   📊 {table}: {count:,} строк")

print("\n🎉 База данных успешно собрана!")
