from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def ensure_agent_loop_schema(connection: AsyncConnection) -> None:
    await connection.execute(
        text(
            """
            ALTER TABLE events
                ADD COLUMN IF NOT EXISTS is_follow_up boolean NOT NULL DEFAULT false,
                ADD COLUMN IF NOT EXISTS anchor_event_id uuid NULL,
                ADD COLUMN IF NOT EXISTS follow_up_streak integer NOT NULL DEFAULT 0,
                ADD COLUMN IF NOT EXISTS topic varchar(100) NULL
            """
        )
    )
    await connection.execute(
        text(
            """
            DO $$
            BEGIN
                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint WHERE conname = 'fk_events_anchor_event_id'
                ) THEN
                    ALTER TABLE events
                        ADD CONSTRAINT fk_events_anchor_event_id
                        FOREIGN KEY (anchor_event_id)
                        REFERENCES events(id)
                        ON DELETE SET NULL;
                END IF;

                IF NOT EXISTS (
                    SELECT 1 FROM pg_constraint WHERE conname = 'chk_events_follow_up_streak_range'
                ) THEN
                    ALTER TABLE events
                        ADD CONSTRAINT chk_events_follow_up_streak_range
                        CHECK (follow_up_streak >= 0 AND follow_up_streak <= 2);
                END IF;

                IF NOT EXISTS (
                    SELECT 1
                    FROM pg_constraint
                    WHERE conname = 'chk_events_follow_up_streak_consistency'
                ) THEN
                    ALTER TABLE events
                        ADD CONSTRAINT chk_events_follow_up_streak_consistency
                        CHECK (
                            (is_follow_up AND follow_up_streak >= 1)
                            OR (NOT is_follow_up AND follow_up_streak = 0)
                        );
                END IF;
            END
            $$;
            """
        )
    )


async def ensure_login_streak_schema(connection: AsyncConnection) -> None:
    await connection.execute(
        text(
            """
            ALTER TABLE users
                ADD COLUMN IF NOT EXISTS login_streak integer NOT NULL DEFAULT 0,
                ADD COLUMN IF NOT EXISTS last_login_at timestamptz NULL
            """
        )
    )
