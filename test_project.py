import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from data.basic.generator import generate_bars, generate_cocktails, generate_people
from data.basic.handler.csv_handler import read_csv, write_csv
from data.basic.handler.json_handler import read_json, write_json
from data.basic.handler.sql_handler import export_to_sql_file
from data.basic.handler.xlsx_handler import read_xlsx, write_xlsx
from data.basic.model_dataclasses import Bar, Cocktail, Person


class ProjectTest(unittest.TestCase):
    def setUp(self) -> None:
        self.people = generate_people(3)
        self.bars = generate_bars(2)
        self.cocktails = generate_cocktails(5, self.people, self.bars)

    def test_relationship_ids_are_valid(self) -> None:
        person_ids = {person.id for person in self.people}
        bar_ids = {bar.id for bar in self.bars}
        for cocktail in self.cocktails:
            self.assertIn(cocktail.bartender_id, person_ids)
            self.assertIn(cocktail.bar_id, bar_ids)

    def test_json_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "people.json"
            write_json(self.people, str(path))
            loaded = read_json(str(path), Person)
            self.assertEqual(self.people, loaded)

    def test_csv_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cocktails.csv"
            write_csv(self.cocktails, str(path))
            loaded = read_csv(str(path), Cocktail)
            self.assertEqual(self.cocktails, loaded)

    def test_xlsx_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dataset.xlsx"
            write_xlsx({"People": self.people, "Bars": self.bars, "Cocktails": self.cocktails}, str(path))
            loaded_people = read_xlsx(str(path), "People", Person)
            loaded_bars = read_xlsx(str(path), "Bars", Bar)
            loaded_cocktails = read_xlsx(str(path), "Cocktails", Cocktail)
            self.assertEqual(self.people, loaded_people)
            self.assertEqual(self.bars, loaded_bars)
            self.assertEqual(self.cocktails, loaded_cocktails)

    def test_sql_export_contains_foreign_key_values(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.sql"
            export_to_sql_file(self.people, self.bars, self.cocktails, str(path))
            sql = path.read_text(encoding="utf-8")
            self.assertIn("INSERT INTO PEOPLE", sql)
            self.assertIn("INSERT INTO BARS", sql)
            self.assertIn("INSERT INTO COCKTAILS", sql)

    def test_oracle_flag_defaults_to_disabled(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(main._is_oracle_enabled())

    def test_oracle_flag_accepts_true_and_false_case_insensitively(self) -> None:
        with patch.dict("os.environ", {"ORACLE_ENABLED": "TrUe"}):
            self.assertTrue(main._is_oracle_enabled())
        with patch.dict("os.environ", {"ORACLE_ENABLED": " false "}):
            self.assertFalse(main._is_oracle_enabled())

    def test_oracle_flag_rejects_invalid_values(self) -> None:
        with patch.dict("os.environ", {"ORACLE_ENABLED": "yes"}):
            with self.assertRaises(RuntimeError):
                main._is_oracle_enabled()

    def test_oracle_disabled_skips_sql_export_and_connection(self) -> None:
        with (
            patch.dict("os.environ", {"ORACLE_ENABLED": "false"}, clear=True),
            patch("main.load_dotenv"),
            patch("builtins.input", side_effect=["1", "1", "1"]),
            patch("main.generate_people", return_value=[]),
            patch("main.generate_bars", return_value=[]),
            patch("main.generate_cocktails", return_value=[]),
            patch("main.write_json"),
            patch("main.read_json", return_value=[]),
            patch("main.write_csv"),
            patch("main.read_csv", return_value=[]),
            patch("main.write_xlsx"),
            patch("main.read_xlsx", return_value=[]),
            patch("main.export_to_sql_file") as export_sql,
            patch("main.get_connection") as connect,
        ):
            main.main()

        export_sql.assert_not_called()
        connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
