"""bonus achievements legendary speech

Revision ID: a1b2c3d4e5f6
Revises: 3e3eacd54888
Create Date: 2026-08-13 18:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "a1b2c3d4e5f6"
down_revision = "3e3eacd54888"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "achievements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("icon", sa.String(length=40), nullable=False),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("target", sa.Integer(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_achievements")),
    )
    op.create_index(op.f("ix_achievements_code"), "achievements", ["code"], unique=True)

    op.create_table(
        "user_achievements",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("achievement_id", sa.Integer(), nullable=False),
        sa.Column("earned_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.Column("source_attempt_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["achievement_id"],
            ["achievements.id"],
            name=op.f("fk_user_achievements_achievement_id_achievements"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["source_attempt_id"],
            ["lesson_attempts.id"],
            name=op.f("fk_user_achievements_source_attempt_id_lesson_attempts"),
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_user_achievements_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_user_achievements")),
        sa.UniqueConstraint("user_id", "achievement_id", name="uq_user_achievements_user_badge"),
    )
    op.create_index(op.f("ix_user_achievements_user_id"), "user_achievements", ["user_id"], unique=False)
    op.create_index(
        op.f("ix_user_achievements_achievement_id"), "user_achievements", ["achievement_id"], unique=False
    )

    op.add_column(
        "lesson_attempts",
        sa.Column("mode", sa.String(length=16), server_default="standard", nullable=False),
    )
    op.add_column(
        "lesson_attempts",
        sa.Column("challenge_lives_starting", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "lesson_attempts",
        sa.Column("challenge_lives_lost", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column("lesson_attempts", sa.Column("deadline_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("lesson_attempts", sa.Column("failure_reason", sa.String(length=32), nullable=True))
    op.create_index(op.f("ix_lesson_attempts_mode"), "lesson_attempts", ["mode"], unique=False)

    op.add_column("lesson_progress", sa.Column("legendary_completed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "lesson_progress",
        sa.Column("legendary_best_score", sa.Integer(), server_default="0", nullable=False),
    )

    op.add_column("exercises", sa.Column("speech_text", sa.Text(), nullable=True))
    op.add_column("exercises", sa.Column("speech_locale", sa.String(length=16), nullable=True))

    op.create_index(op.f("ix_xp_events_created_at"), "xp_events", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_xp_events_created_at"), table_name="xp_events")
    op.drop_column("exercises", "speech_locale")
    op.drop_column("exercises", "speech_text")
    op.drop_column("lesson_progress", "legendary_best_score")
    op.drop_column("lesson_progress", "legendary_completed_at")
    op.drop_index(op.f("ix_lesson_attempts_mode"), table_name="lesson_attempts")
    op.drop_column("lesson_attempts", "failure_reason")
    op.drop_column("lesson_attempts", "deadline_at")
    op.drop_column("lesson_attempts", "challenge_lives_lost")
    op.drop_column("lesson_attempts", "challenge_lives_starting")
    op.drop_column("lesson_attempts", "mode")
    op.drop_index(op.f("ix_user_achievements_achievement_id"), table_name="user_achievements")
    op.drop_index(op.f("ix_user_achievements_user_id"), table_name="user_achievements")
    op.drop_table("user_achievements")
    op.drop_index(op.f("ix_achievements_code"), table_name="achievements")
    op.drop_table("achievements")
