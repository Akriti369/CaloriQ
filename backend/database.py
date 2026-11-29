"""
SQLite Database Manager
FoodScanner AI Food Nutrition Scanner
"""

import sqlite3
from datetime import datetime

from backend.config import DATABASE_PATH


class DatabaseManager:
    """
    Handles all SQLite database operations.
    """

    def __init__(self):
        self.database = DATABASE_PATH
        self.create_tables()

    # ======================================================
    # DATABASE CONNECTION
    # ======================================================

    def connect(self):
        """
        Create and return a SQLite database connection.
        """

        connection = sqlite3.connect(
            self.database
        )

        connection.row_factory = sqlite3.Row

        return connection

    # ======================================================
    # CREATE TABLES & SAFE MIGRATION
    # ======================================================

    def create_tables(self):
        """
        Create the scan_history table if it does not exist,
        and add items_json if upgrading from an older schema.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scan_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    image_name TEXT NOT NULL,

                    prediction TEXT NOT NULL,

                    confidence REAL NOT NULL,

                    calories REAL DEFAULT 0,

                    protein REAL DEFAULT 0,

                    fat REAL DEFAULT 0,

                    carbs REAL DEFAULT 0,

                    fiber REAL DEFAULT 0,

                    sugar REAL DEFAULT 0,

                    health_score TEXT DEFAULT 'Unknown',

                    items_json TEXT DEFAULT '[]',

                    scan_time TEXT NOT NULL
                )
            """)

            cursor.execute("PRAGMA table_info(scan_history)")
            existing_columns = {row["name"] for row in cursor.fetchall()}

            if "items_json" not in existing_columns:
                cursor.execute("""
                    ALTER TABLE scan_history
                    ADD COLUMN items_json TEXT DEFAULT '[]'
                """)

            connection.commit()

        finally:
            connection.close()

    # ======================================================
    # ADD SCAN
    # ======================================================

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
        health_score,
        items_json="[]"
    ):
        """
        Save a food scan to the database.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO scan_history (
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
                    items_json,
                    scan_time
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                items_json,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ))

            connection.commit()

        finally:
            connection.close()

    # ======================================================
    # GET HISTORY
    # ======================================================

    def get_history(self):
        """
        Return all scans from newest to oldest.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT *
                FROM scan_history
                ORDER BY id DESC
            """)

            return cursor.fetchall()

        finally:
            connection.close()

    # ======================================================
    # GET SINGLE SCAN
    # ======================================================

    def get_scan(self, scan_id):
        """
        Return one scan by its ID.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT *
                FROM scan_history
                WHERE id = ?
            """, (scan_id,))

            return cursor.fetchone()

        finally:
            connection.close()

    # ======================================================
    # DELETE SCAN
    # ======================================================

    def delete_scan(self, scan_id):
        """
        Delete one scan by its ID.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM scan_history
                WHERE id = ?
            """, (scan_id,))

            connection.commit()

        finally:
            connection.close()

    # ======================================================
    # CLEAR HISTORY
    # ======================================================

    def clear_history(self):
        """
        Delete all scan history.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM scan_history
            """)

            connection.commit()

        finally:
            connection.close()

    # ======================================================
    # TOTAL SCANS
    # ======================================================

    def total_scans(self):
        """
        Return total number of saved scans.
        """

        connection = self.connect()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM scan_history
            """)

            result = cursor.fetchone()

            return result["total"]

        finally:
            connection.close()


# ==========================================================
# DATABASE INSTANCE
# ==========================================================

db = DatabaseManager()