"""
SQLite Database Manager
FoodScanner
"""

import sqlite3
from datetime import datetime

from backend.config import DATABASE_PATH


class DatabaseManager:
    def __init__(self):
        self.database = DATABASE_PATH
        self.create_tables()

    def connect(self):
        conn = sqlite3.connect(self.database)
        conn.row_factory = sqlite3.Row
        return conn

    def create_tables(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_name TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            calories REAL,
            protein REAL,
            fat REAL,
            carbs REAL,
            fiber REAL,
            sugar REAL,
            health_score TEXT,
            scan_time TEXT NOT NULL
        )
        """)

        conn.commit()
        conn.close()

    def add_scan(
        self,
        image_name,
        prediction,
        confidence,
        calories,
        protein,
        fat,
        carbs,
        fiber,
        sugar,
        health_score
    ):

        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO scan_history(
            image_name,
            prediction,
            confidence,
            calories,
            protein,
            fat,
            carbs,
            fiber,
            sugar,
            health_score,
            scan_time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            image_name,
            prediction,
            confidence,
            calories,
            protein,
            fat,
            carbs,
            fiber,
            sugar,
            health_score,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        conn.close()

    def get_history(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT *
        FROM scan_history
        ORDER BY id DESC
        """)

        rows = cursor.fetchall()

        conn.close()

        return rows

    def get_scan(self, scan_id):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT *
        FROM scan_history
        WHERE id = ?
        """, (scan_id,))

        row = cursor.fetchone()

        conn.close()

        return row

    def delete_scan(self, scan_id):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        DELETE FROM scan_history
        WHERE id = ?
        """, (scan_id,))

        conn.commit()
        conn.close()

    def clear_history(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM scan_history")

        conn.commit()
        conn.close()

    def total_scans(self):
        conn = self.connect()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT COUNT(*) as total
        FROM scan_history
        """)

        total = cursor.fetchone()["total"]

        conn.close()

        return total


db = DatabaseManager()