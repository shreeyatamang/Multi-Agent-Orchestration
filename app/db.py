import os
from psycopg import Connection
from psycopg.rows import dict_row
from langgraph.checkpoint.postgres import PostgresSaver


def get_checkpointer():
    conn = Connection.connect(
        os.getenv("DATABASE_URL"),
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    )
    saver = PostgresSaver(conn)
    saver.setup()
    return saver