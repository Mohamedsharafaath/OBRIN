import os
from unittest.mock import patch

from db.connection import create_connection


with patch.dict(os.environ, {"DB_HOST": "127.0.0.1"}):
    with patch("psycopg.connect", side_effect=Exception("Simulated failure")):
        create_connection()