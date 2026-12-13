"""Print the current SQLite schema and declared foreign keys."""

import argparse
from pathlib import Path

import database as db


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        type=Path,
        default=db.DB_PATH,
        help="SQLite database to inspect (default: perpustakaan.db)",
    )
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error(f"Database tidak ditemukan: {args.database}")

    db.DB_PATH = args.database
    conn = db.koneksi()
    try:
        tables = conn.execute(
            """SELECT name FROM sqlite_master
               WHERE type='table' AND name NOT LIKE 'sqlite_%'
               ORDER BY name"""
        ).fetchall()
        for (table_name,) in tables:
            columns = conn.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()
            foreign_keys = conn.execute(
                f"PRAGMA foreign_key_list({table_name})"
            ).fetchall()
            print(f"{table_name}:")
            for column in columns:
                markers = []
                if column["pk"]:
                    markers.append("PK")
                if column["notnull"]:
                    markers.append("NOT NULL")
                marker_text = f" [{', '.join(markers)}]" if markers else ""
                print(f"  {column['name']} {column['type']}{marker_text}")
            if foreign_keys:
                for key in foreign_keys:
                    print(
                        f"  FK {key['from']} -> "
                        f"{key['table']}.{key['to']} "
                        f"(ON DELETE {key['on_delete']})"
                    )
            else:
                print("  FK -")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
