import mysql.connector
from mysql.connector.pooling import MySQLConnectionPool
from pathlib import Path
from threading import Lock

from config import Config
_pool = None
_pool_lock = Lock()


def get_connection_pool():
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                database = {
                    key: value
                    for key, value in Config.DATABASE.items()
                    if key != "DB_SSL_CA" and value not in (None, "")
                }
                ca_path = Config.DATABASE.get("DB_SSL_CA")
                if ca_path:
                    ca_file = Path(ca_path)
                    if not ca_file.is_absolute():
                        ca_file = Path(__file__).resolve().parent.parent / ca_file
                    if ca_file.is_file():
                        database["ssl_ca"] = str(ca_file)

                _pool = MySQLConnectionPool(
                    pool_name="aushadhi_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    **database,
                )
    return _pool


def get_connection():
    return get_connection_pool().get_connection()


def fetch_one(query, params=()):
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchone()
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            connection.close()


def fetch_all(query, params=()):
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            connection.close()


def execute(query, params=()):
    connection = get_connection()
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        return cursor.lastrowid
    except Exception:
        connection.rollback()
        raise
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            connection.close()
