import os
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver


def get_checkpointer():
    pool = ConnectionPool(
        os.getenv("DATABASE_URL"),
        min_size=1,
        max_size=4,
        check=ConnectionPool.check_connection,
        max_idle=60,
        kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
    )
    saver = PostgresSaver(pool)
    saver.setup()
    return saver