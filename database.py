import psycopg2
from psycopg2 import sql

# Настройки подключения к вашей локальной БД
DB_CONFIG = {
    "database": "search_engine_db",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": "5432"
}


def get_connection():
    try:
        # Устанавливаем соединение с БД
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.OperationalError as e:
        # Вывод ошибки подключения
        print(f"Ошибка подключения к БД: {e}")
        return None


# READ: Получение всех источников
def get_all_sources():
    conn = get_connection()
    if not conn: return []
    try:
        cur = conn.cursor()
        # Выбираем столбцы для отображения
        cur.execute("SELECT base_url, name, last_indexing_datetime FROM Source ORDER BY name;")
        data = cur.fetchall()
        cur.close()
        return data
    except psycopg2.Error as e:
        print(f"Ошибка SELECT: {e}")
        return []
    finally:
        conn.close()


# CREATE: Добавление нового источника
def insert_source(base_url, name):
    conn = get_connection()
    if not conn: return False
    try:
        cur = conn.cursor()
        cur.execute(
            f"""INSERT INTO Source (base_url, name, last_indexing_datetime) VALUES ('{base_url}', '{name}', NOW());"""
        )
        conn.commit()
        cur.close()
        return True
    except psycopg2.Error as e:
        print(f"Ошибка INSERT: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


# UPDATE: Обновление источника
def update_source(old_base_url, new_base_url, new_name):
    conn = get_connection()
    if not conn: return False
    try:
        cur = conn.cursor()
        cur.execute(
            f"""UPDATE Source SET base_url = '{new_base_url}', name = '{new_name}' WHERE base_url = '{old_base_url}';"""
        )
        conn.commit()
        cur.close()
        return True
    except psycopg2.Error as e:
        print(f"Ошибка UPDATE: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


# DELETE: Удаление источника
def delete_source(base_url):
    conn = get_connection()
    if not conn: return False
    try:
        cur = conn.cursor()
        cur.execute(
            f"""DELETE FROM Source WHERE base_url = '{base_url}';"""
        )
        conn.commit()
        cur.close()
        return True
    except psycopg2.Error as e:
        print(f"Ошибка DELETE: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()