"""Simple command line TODO list.

Usage:
    python todo.py add "Buy milk"
    python todo.py list
    python todo.py done 1
    python todo.py delete 1
"""
import argparse
import logging
import os
import sqlite3
import sys

from migrate import migrate

log = logging.getLogger("todo")


def connect(db_path):
    migrate(db_path)  # make sure the database schema is up to date
    return sqlite3.connect(db_path)


def add_task(conn, title):
    title = title.strip()
    if not title:
        raise ValueError("title must not be empty")
    cur = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    conn.commit()
    log.info("task added id=%s", cur.lastrowid)
    return cur.lastrowid


def list_tasks(conn):
    rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id")
    return [{"id": r[0], "title": r[1], "done": bool(r[2])} for r in rows]


def mark_done(conn, task_id):
    cur = conn.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
    conn.commit()
    return cur.rowcount == 1


def delete_task(conn, task_id):
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return cur.rowcount == 1


def main(argv=None):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    parser = argparse.ArgumentParser(description="Simple TODO list")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add").add_argument("title")
    sub.add_parser("list")
    sub.add_parser("done").add_argument("id", type=int)
    sub.add_parser("delete").add_argument("id", type=int)
    args = parser.parse_args(argv)

    conn = connect(os.environ.get("TODO_DB", "todo.db"))

    if args.command == "add":
        try:
            task_id = add_task(conn, args.title)
        except ValueError as e:
            print("Error:", e)
            return 1
        print(f"Added task {task_id}")
    elif args.command == "list":
        tasks = list_tasks(conn)
        if not tasks:
            print("No tasks yet")
        for t in tasks:
            mark = "x" if t["done"] else " "
            print(f"[{mark}] {t['id']}. {t['title']}")
    elif args.command == "done":
        if not mark_done(conn, args.id):
            print(f"Task {args.id} not found")
            return 1
        print(f"Task {args.id} is done")
    elif args.command == "delete":
        if not delete_task(conn, args.id):
            print(f"Task {args.id} not found")
            return 1
        print(f"Task {args.id} deleted")

    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
