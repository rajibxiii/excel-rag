import sqlite3
import pandas as pd
from typing import List

def parse_sqlite_db(file_path: str) -> List[str]:
    chunks = []

    try:
        conn = sqlite3.connect(file_path)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        for table_name in tables:
            table_name = table_name[0]

            if table_name.startswith('sqlite_'):
                continue

            try:
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns_info = cursor.fetchall()
                column_names = [col[1] for col in columns_info]
                column_types = [col[2] for col in columns_info]

                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]

                df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 100", conn)

                text_chunk = f"Table: {table_name}\n"
                text_chunk += f"Total Rows: {row_count}\n"
                text_chunk += f"Columns: {', '.join([f'{name} ({dtype})' for name, dtype in zip(column_names, column_types)])}\n\n"
                text_chunk += "Sample Data:\n"
                text_chunk += df.to_string(index=False)

                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    text_chunk += "\n\nNumeric Column Statistics:\n"
                    text_chunk += df[numeric_cols].describe().to_string()

                chunks.append(text_chunk)

            except Exception as e:
                print(f"Warning: Could not process table {table_name}: {str(e)}")
                continue

        conn.close()

        if not chunks:
            raise ValueError("No valid tables found in database")

        return chunks

    except Exception as e:
        raise ValueError(f"Error reading SQLite database: {str(e)}")