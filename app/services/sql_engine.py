from typing import List, Tuple
import mysql.connector
from mysql.connector import Error
from openai import OpenAI
from app import state


def get_connection():
    # Get a connection from the pool. Returns it to the pool automatically when closed.
    if state.DB_POOL is None:
        raise RuntimeError("DB_POOL is not initialized")
    return state.DB_POOL.get_connection()


BLOCKED = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER",
    "CREATE", "TRUNCATE", "REPLACE", "GRANT", "REVOKE"
}


def enforce_safety(sql: str) -> str:
    # Normalize SQL and block any non-SELECT statements.
    cleaned = sql.strip().rstrip(";")
    first_word = cleaned.split()[0].upper() if cleaned.split() else ""
    if first_word in BLOCKED:
        raise ValueError(f"Blocked operation '{first_word}'. Only SELECT queries are permitted.")
    if first_word != "SELECT":
        raise ValueError(f"Unrecognized query type '{first_word}'. Only SELECT queries are permitted.")
    return cleaned


def run_safe_query(conn: mysql.connector.MySQLConnection, sql: str, max_rows: int) -> Tuple[List[str], List[tuple]]:
    # Enforce safety before executing and return a bounded number of rows.
    safe_sql = enforce_safety(sql)
    cursor = conn.cursor(buffered=True)
    cursor.execute(safe_sql)
    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchmany(max_rows)
    return columns, rows


def create_mysql_connection(host: str, port: int, user: str, password: str, database: str):
    # Create a direct MySQL connector connection.
    return mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=database,
    )
