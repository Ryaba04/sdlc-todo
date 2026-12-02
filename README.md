# Simple TODO list

Course project for "Software development and maintenance lifecycle".
A simple TODO list app (window + command line) written in Python. It uses SQLite and has no external dependencies.

## Requirements

- Python 3.10+

## Window app

```bash
python3 gui.py
```

Type a task and press Add (or Enter). Select a task and press Mark done or Delete.

## Run in terminal

```bash
python3 todo.py add "Buy milk"
python3 todo.py list
python3 todo.py done 1
python3 todo.py delete 1
```

The database file is `todo.db` by default. Another file can be used with the `TODO_DB` environment variable:

```bash
TODO_DB=my.db python3 todo.py list
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Database migrations

Migrations are plain SQL files in `migrations/`. They are applied in order, and each one runs only once.
Applied versions are stored in the `schema_version` table.

- `001_create_tasks.sql` creates the `tasks` table
- `002_add_done_column.sql` adds the `done` column (old tasks get `done = 0`)

Run migrations manually:

```bash
python3 migrate.py
```

The app also runs migrations automatically on start.

To add a new migration, create the next file, e.g. `migrations/003_add_created_at.sql`.

## Automation (CI)

GitHub Actions (`.github/workflows/ci.yml`) runs on every push and pull request:

1. syntax check
2. unit tests
3. migrations on a fresh database
4. smoke test of the app
