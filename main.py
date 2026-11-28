import os
import sys

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv() -> bool:
        """Fall back to process environment variables if python-dotenv is unavailable."""
        return False

from data.basic.model_dataclasses import Person, Bar, Cocktail
from data.basic.generator import generate_people, generate_bars, generate_cocktails
from data.basic.handler.json_handler import write_json, read_json
from data.basic.handler.csv_handler import write_csv, read_csv
from data.basic.handler.xlsx_handler import write_xlsx, read_xlsx
from data.basic.handler.sql_handler import (
    create_tables,
    export_to_sql_file,
    get_connection,
    insert_all,
)


def _is_oracle_enabled() -> bool:
    value = os.getenv("ORACLE_ENABLED", "false").strip().lower()
    if value not in {"true", "false"}:
        raise RuntimeError("Az ORACLE_ENABLED értéke csak 'true' vagy 'false' lehet.")
    return value == "true"


def main() -> None:
    load_dotenv()
    oracle_enabled = _is_oracle_enabled()

    n_people = int(input("Hány pultost (Person) generáljak? "))
    n_bars = int(input("Hány bárt (Bar) generáljak? "))
    n_cocktails = int(input("Hány koktélt (Cocktail) generáljak? "))

    # 1. Generálás
    people = generate_people(n_people)
    bars = generate_bars(n_bars)
    cocktails = generate_cocktails(n_cocktails, people, bars)

    # 2. JSON -> output/
    write_json(people, "output/people.json")
    write_json(bars, "output/bars.json")
    write_json(cocktails, "output/cocktails.json")
    print("JSON visszaolvasva (Cocktails):", len(read_json("output/cocktails.json", Cocktail)))

    # 3. CSV -> output2/
    write_csv(people, "output2/people.csv")
    write_csv(bars, "output2/bars.csv")
    write_csv(cocktails, "output2/cocktails.csv")
    print("CSV visszaolvasva (Bars):", len(read_csv("output2/bars.csv", Bar)))

    # 4. XLSX -> output3/dataset.xlsx
    write_xlsx({"People": people, "Bars": bars, "Cocktails": cocktails}, "output3/dataset.xlsx")
    print("XLSX visszaolvasva (People):", len(read_xlsx("output3/dataset.xlsx", "People", Person)))

    if not oracle_enabled:
        print("Oracle-rész kihagyva (ORACLE_ENABLED=false).")
        return

    # 5. Oracle SQL fájl
    export_to_sql_file(people, bars, cocktails, "output_oracle.sql")
    print("SQL fájl elkészült: output_oracle.sql")

    oracle_user = os.getenv("ORACLE_USER")
    oracle_password = os.getenv("ORACLE_PASSWORD")
    oracle_dsn = os.getenv("ORACLE_DSN")
    missing = [
        name
        for name, value in (
            ("ORACLE_USER", oracle_user),
            ("ORACLE_PASSWORD", oracle_password),
            ("ORACLE_DSN", oracle_dsn),
        )
        if not value
    ]
    if missing:
        raise RuntimeError(
            "Hiányzó Oracle környezeti változó(k): " + ", ".join(missing)
        )

    try:
        import oracledb
    except ImportError as exc:
        raise RuntimeError(
            "Az élő Oracle kapcsolathez telepíteni kell az oracledb csomagot."
        ) from exc

    conn = None
    try:
        conn = get_connection(oracle_user, oracle_password, oracle_dsn)
        create_tables(conn)
        insert_all(conn, people, bars, cocktails)
        print(
            "Oracle táblák létrehozva és rekordok beszúrva "
            f"(People: {len(people)}, Bars: {len(bars)}, Cocktails: {len(cocktails)})."
        )
    except (oracledb.Error, RuntimeError) as exc:
        print(f"HIBA: Az Oracle művelet nem sikerült: {exc}", file=sys.stderr)
        return
    finally:
        if conn is not None:
            conn.close()

if __name__ == "__main__":
    main()