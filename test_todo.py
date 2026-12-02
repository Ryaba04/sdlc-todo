import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import todo  # noqa: E402
from migrate import migrate  # noqa: E402


class TodoTest(unittest.TestCase):
    def setUp(self):
        # Arrange: every test gets its own empty database file
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        self.conn = todo.connect(self.db_path)

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_add_and_list_task(self):
        todo.add_task(self.conn, "Buy milk")
        tasks = todo.list_tasks(self.conn)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["title"], "Buy milk")
        self.assertFalse(tasks[0]["done"])

    def test_empty_title_is_rejected(self):
        with self.assertRaises(ValueError):
            todo.add_task(self.conn, "   ")

    def test_mark_done(self):
        task_id = todo.add_task(self.conn, "Study Git")
        self.assertTrue(todo.mark_done(self.conn, task_id))
        self.assertTrue(todo.list_tasks(self.conn)[0]["done"])

    def test_mark_done_unknown_task(self):
        self.assertFalse(todo.mark_done(self.conn, 999))

    def test_delete_task(self):
        task_id = todo.add_task(self.conn, "Temporary")
        self.assertTrue(todo.delete_task(self.conn, task_id))
        self.assertEqual(todo.list_tasks(self.conn), [])


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_all_migrations_applied(self):
        migrate(self.db_path)
        conn = sqlite3.connect(self.db_path)
        versions = [r[0] for r in conn.execute("SELECT version FROM schema_version ORDER BY version")]
        conn.close()
        self.assertEqual(versions, [1, 2])

    def test_migrate_twice_is_safe(self):
        migrate(self.db_path)
        migrate(self.db_path)  # must not fail or apply anything again

    def test_old_data_survives_migration_002(self):
        # Database in the old state: only migration 001 applied
        conn = sqlite3.connect(self.db_path)
        conn.execute("CREATE TABLE schema_version (version INTEGER PRIMARY KEY)")
        conn.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL)")
        conn.execute("INSERT INTO schema_version VALUES (1)")
        conn.execute("INSERT INTO tasks (title) VALUES ('old task')")
        conn.commit()
        conn.close()

        migrate(self.db_path)

        conn = sqlite3.connect(self.db_path)
        row = conn.execute("SELECT title, done FROM tasks").fetchone()
        conn.close()
        self.assertEqual(row, ("old task", 0))


if __name__ == "__main__":
    unittest.main()
