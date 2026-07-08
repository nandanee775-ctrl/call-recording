"""Read data from a CSV file and load it into a MySQL table.

Credentials and settings live in config.py.

Usage:
    pip install -r requirement.txt
    python main.py
"""

import csv
import sys

import mysql.connector

import config


# Maps CSV header names to the existing table's column names
COLUMN_MAP = {
    "Loan No": "loan_no",
    "Call Recording Upload": "call_recording_upload",
    "Transcription": "transcription",
}


def read_csv(file_path):
    with open(file_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [row for row in reader]
    return header, rows


def insert_rows(cursor, header, rows):
    db_columns = [COLUMN_MAP[col] for col in header]
    columns = ", ".join(f"`{col}`" for col in db_columns)
    placeholders = ", ".join(["%s"] * len(db_columns))
    query = f"INSERT INTO `{config.TABLE_NAME}` ({columns}) VALUES ({placeholders})"
    cursor.executemany(query, rows)


def main():
    header, rows = read_csv(config.CSV_FILE)
    print(f"Read {len(rows)} rows, columns: {header}")

    conn = mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )
    cursor = conn.cursor()

    insert_rows(cursor, header, rows)
    conn.commit()

    print(f"Inserted {cursor.rowcount} rows into `{config.TABLE_NAME}`")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    try:
        main()
    except mysql.connector.Error as e:
        sys.exit(f"MySQL error: {e}")
    except FileNotFoundError:
        sys.exit(f"File not found: {config.CSV_FILE}")
