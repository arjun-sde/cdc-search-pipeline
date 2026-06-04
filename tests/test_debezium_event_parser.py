import unittest

from app.parsers.debezium_event_parser import DebeziumEventParser


class DebeziumEventParserTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = DebeziumEventParser(document_id_field="id")

    def test_parse_create_event(self) -> None:
        message = {
            "before": None,
            "after": {"id": 42, "name": "Dock"},
            "source": {"schema": "public", "table": "products", "lsn": 99},
            "op": "c",
            "ts_ms": 1234,
        }

        change = self.parser.parse(message)

        self.assertEqual(change.operation, "c")
        self.assertEqual(change.table_name, "products")
        self.assertEqual(change.document_id, "42")
        self.assertEqual(change.document, {"id": 42, "name": "Dock"})

    def test_parse_delete_event_uses_before_image(self) -> None:
        message = {
            "before": {"id": 8, "name": "Old Product"},
            "after": None,
            "source": {"schema": "public", "table": "products", "lsn": 100},
            "op": "d",
            "ts_ms": 4567,
        }

        change = self.parser.parse(message)

        self.assertEqual(change.operation, "d")
        self.assertEqual(change.document_id, "8")
        self.assertIsNone(change.document)

    def test_parse_rejects_unknown_operation(self) -> None:
        with self.assertRaises(ValueError):
            self.parser.parse({"op": "x", "source": {}, "after": {"id": 1}})


if __name__ == "__main__":
    unittest.main()
