from contextlib import contextmanager

from psycopg import connect
from psycopg.rows import dict_row


@contextmanager
def get_connection(database_url: str):
    connection = connect(database_url, row_factory=dict_row)
    try:
        yield connection
    finally:
        connection.close()
