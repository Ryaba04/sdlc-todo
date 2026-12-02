-- Migration 002: add "done" status to tasks
-- Existing tasks get done = 0 (not done), so old data keeps working.
ALTER TABLE tasks ADD COLUMN done INTEGER NOT NULL DEFAULT 0;
