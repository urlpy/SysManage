import unittest
from unittest.mock import MagicMock
from utils.base_de_datos import Database


class TestDatabase(unittest.TestCase):
    def test_conectar(self):
        db = Database()
        db.conectar = MagicMock(return_value=True)
        db.conn = "conexion"

        self.assertIsNotNone(db.conn)

    def test_cerrar(self):
        db = Database()
        db.conn = MagicMock()

        db.cerrar()

        self.assertIsNone(db.conn)

    def test_cursor(self):
        db = Database()
        db.conn = MagicMock()
        db.conn.cursor.return_value = "cursor"

        cursor = db.cursor()

        self.assertEqual(cursor, "cursor")
