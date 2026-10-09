"""Add course_catalog and semesters tables

Revision ID: 2a1b3c4d5e6f
Revises: 59d3ce86f4a6
Create Date: 2026-07-02 10:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import sqlalchemy_utils

revision: str = '2a1b3c4d5e6f'
down_revision: Union[str, Sequence[str], None] = '59d3ce86f4a6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # course_catalog
    op.create_table(
        'course_catalog',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(20), nullable=False),
        sa.Column('title', sa.String(300), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('credits', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('prerequisites', sa.Text(), nullable=True),
        sa.Column('learning_outcomes', sa.Text(), nullable=True),
        sa.Column('syllabus', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_course_catalog_code'), 'course_catalog', ['code'], unique=False)

    # semesters
    op.create_table(
        'semesters',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # Add FK constraints from course_offerings to the new tables
    op.create_foreign_key(
        'fk_course_offerings_catalog', 'course_offerings',
        'course_catalog', ['course_catalog_id'], ['id']
    )
    op.create_foreign_key(
        'fk_course_offerings_semester', 'course_offerings',
        'semesters', ['semester_id'], ['id']
    )


def downgrade() -> None:
    op.drop_constraint('fk_course_offerings_semester', 'course_offerings', type_='foreignkey')
    op.drop_constraint('fk_course_offerings_catalog', 'course_offerings', type_='foreignkey')
    op.drop_table('semesters')
    op.drop_index(op.f('ix_course_catalog_code'), table_name='course_catalog')
    op.drop_table('course_catalog')
