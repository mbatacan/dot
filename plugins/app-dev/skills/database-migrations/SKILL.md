---
name: database-migrations
description: >-
  Write or review PostgreSQL schema migrations (Supabase CLI SQL migrations, or Alembic for
  SQLAlchemy services) — lock-safe operations, expand/contract for zero downtime, batched
  backfills, row-level security, rollback plan. Usage: /database-migrations
  <migration-file-or-description>
---

Write or review the migration for: $ARGUMENTS

No argument: review the migration files changed on this branch. If none changed, ask what schema change to write.

Examples:
- `/database-migrations`
- `/database-migrations supabase/migrations/20261101_add_plan.sql`
- `/database-migrations add a nullable plan column to accounts`

The argument is a migration file (review) or a description of the schema change (write). Detect the tool: `supabase/migrations/*.sql` means Supabase CLI; `alembic.ini` / `alembic/versions/` means Alembic. Say which one you found.

## Step 1: Understand the change and the table

Find the table's size and traffic if you can (ask if unknown). A change that is instant on a small table can lock a large one for minutes. State whether the table is "small" or "large or busy" and apply the matching level of care.

## Step 2: Work through the checklist

`references/checklist.md` covers lock-safe operations, expand/contract sequencing, backfills, constraints and indexes, RLS, and rollback. For a review, check each item against the SQL and report findings with file:line. For a new migration, write it so that it passes the checklist.

## Step 3: Verify without touching real data

Apply the migration to a disposable database first: a local Supabase stack (`supabase db reset`), a Supabase branch, or a throwaway Postgres container. Never run a migration against production from this skill. Do not run `supabase db push` or `alembic upgrade` against a remote database unless the user explicitly asks for that specific action.

## Step 4: Report

The migration (or findings), its lock behavior in one line per statement for a large table, the ship order relative to the app deploy (see `/app-deploy`), and the exact rollback steps. If a step cannot be made safe on a large table, say so and give the multi-release alternative.
