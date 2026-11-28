from pathlib import Path

from data.basic.model_dataclasses import Person, Bar, Cocktail


def get_connection(user: str, password: str, dsn: str):
    try:
        import oracledb
    except ImportError as exc:
        raise RuntimeError("Az élő Oracle kapcsolathez telepíteni kell az oracledb csomagot.") from exc
    try:
        return oracledb.connect(user=user, password=password, dsn=dsn)
    except (oracledb.Error, OSError) as exc:
        raise RuntimeError(
            "Az Oracle-kapcsolat nem sikerült. Ellenőrizd a hálózatot, "
            "a VPN-t és az ORACLE_DSN értékét."
        ) from exc


def create_tables(conn) -> None:
    try:
        import oracledb
    except ImportError as exc:
        raise RuntimeError("Az élő Oracle kapcsolathez telepíteni kell az oracledb csomagot.") from exc

    cursor = conn.cursor()
    # 1. Törlés: előbb a gyermek, utána a szülők
    for table in ["COCKTAILS", "BARS", "PEOPLE"]:
        try:
            cursor.execute(f"DROP TABLE {table} CASCADE CONSTRAINTS")
        except oracledb.DatabaseError:
            pass

    # 2. Létrehozás: előbb a szülők, utána a gyermek
    cursor.execute("""
        CREATE TABLE PEOPLE (
            id VARCHAR2(20) PRIMARY KEY,
            name VARCHAR2(100) NOT NULL,
            age NUMBER(3) NOT NULL,
            male NUMBER(1) NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE BARS (
            id VARCHAR2(20) PRIMARY KEY,
            name VARCHAR2(150) NOT NULL,
            city VARCHAR2(100) NOT NULL,
            rating NUMBER(2, 1) NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE COCKTAILS (
            id VARCHAR2(20) PRIMARY KEY,
            name VARCHAR2(150) NOT NULL,
            base_spirit VARCHAR2(50) NOT NULL,
            volume_dl NUMBER(4, 1) NOT NULL,
            alcohol_percent NUMBER(4, 1) NOT NULL,
            price_huf NUMBER(6) NOT NULL,
            bartender_id VARCHAR2(20) NOT NULL,
            bar_id VARCHAR2(20) NOT NULL,
            CONSTRAINT fk_cocktail_bartender FOREIGN KEY (bartender_id) REFERENCES PEOPLE(id),
            CONSTRAINT fk_cocktail_bar FOREIGN KEY (bar_id) REFERENCES BARS(id)
        )
    """)
    conn.commit()
    cursor.close()


def insert_all(conn, people: list[Person], bars: list[Bar], cocktails: list[Cocktail]) -> None:
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT INTO PEOPLE (id, name, age, male) VALUES (:1, :2, :3, :4)",
        [(p.id, p.name, p.age, 1 if p.male else 0) for p in people],
    )
    cursor.executemany(
        "INSERT INTO BARS (id, name, city, rating) VALUES (:1, :2, :3, :4)",
        [(b.id, b.name, b.city, b.rating) for b in bars],
    )
    cursor.executemany(
        """INSERT INTO COCKTAILS
           (id, name, base_spirit, volume_dl, alcohol_percent, price_huf, bartender_id, bar_id)
           VALUES (:1, :2, :3, :4, :5, :6, :7, :8)""",
        [
            (c.id, c.name, c.base_spirit, c.volume_dl, c.alcohol_percent, c.price_huf, c.bartender_id, c.bar_id)
            for c in cocktails
        ],
    )
    conn.commit()
    cursor.close()


def export_to_sql_file(
    people: list[Person], bars: list[Bar], cocktails: list[Cocktail], filepath: str = "output_oracle.sql"
) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for p in people:
            name = p.name.replace("'", "''")
            f.write(f"INSERT INTO PEOPLE VALUES ('{p.id}', '{name}', {p.age}, {1 if p.male else 0});\n")
        for b in bars:
            name = b.name.replace("'", "''")
            city = b.city.replace("'", "''")
            f.write(f"INSERT INTO BARS VALUES ('{b.id}', '{name}', '{city}', {b.rating});\n")
        for c in cocktails:
            name = c.name.replace("'", "''")
            f.write(
                f"INSERT INTO COCKTAILS VALUES ('{c.id}', '{name}', '{c.base_spirit}', "
                f"{c.volume_dl}, {c.alcohol_percent}, {c.price_huf}, '{c.bartender_id}', '{c.bar_id}');\n"
            )
        f.write("COMMIT;\n\n")
        f.write("SELECT * FROM PEOPLE;\nSELECT * FROM BARS;\nSELECT * FROM COCKTAILS;\n")