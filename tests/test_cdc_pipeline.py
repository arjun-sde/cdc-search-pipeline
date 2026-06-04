import json
import os
import tempfile
import unittest

from app.consumers.impl.file_cdc_event_consumer import FileCDCEventConsumer
from app.parsers.debezium_event_parser import DebeziumEventParser
from app.pipeline.cdc_pipeline import CDCPipeline
from app.search.impl.mock_search_sink import MockSearchSink
from app.search_indexers.impl.debezium_search_indexer_impl import DebeziumSearchIndexerImpl


class CDCPipelineTestCase(unittest.TestCase):
    def test_pipeline_projects_documents_into_mock_index(self) -> None:
        sample_events = [
            {
                "before": None,
                "after": {"id": 1, "name": "Keyboard"},
                "source": {"schema": "public", "table": "products", "lsn": 1},
                "op": "c",
                "ts_ms": 1000,
            },
            {
                "before": {"id": 1, "name": "Keyboard"},
                "after": {"id": 1, "name": "Mechanical Keyboard"},
                "source": {"schema": "public", "table": "products", "lsn": 2},
                "op": "u",
                "ts_ms": 2000,
            },
            {
                "before": None,
                "after": {"id": 2, "name": "Mouse"},
                "source": {"schema": "public", "table": "products", "lsn": 3},
                "op": "c",
                "ts_ms": 3000,
            },
            {
                "before": {"id": 2, "name": "Mouse"},
                "after": None,
                "source": {"schema": "public", "table": "products", "lsn": 4},
                "op": "d",
                "ts_ms": 4000,
            },
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            events_path = os.path.join(temp_dir, "events.jsonl")
            index_path = os.path.join(temp_dir, "index.json")

            with open(events_path, "w", encoding="utf-8") as handle:
                for event in sample_events:
                    handle.write(json.dumps(event))
                    handle.write("\n")

            consumer = FileCDCEventConsumer(events_path)
            sink = MockSearchSink(index_path)
            parser = DebeziumEventParser(document_id_field="id")
            indexer = DebeziumSearchIndexerImpl(parser=parser, sink=sink)
            pipeline = CDCPipeline(consumer=consumer, search_indexer=indexer)

            pipeline.run()

            with open(index_path, "r", encoding="utf-8") as handle:
                projection = json.load(handle)

            self.assertEqual(
                projection,
                {
                    "1": {"id": 1, "name": "Mechanical Keyboard"},
                },
            )


if __name__ == "__main__":
    unittest.main()
