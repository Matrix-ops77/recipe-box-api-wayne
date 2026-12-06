"""Add ratings table

Revision ID: a1373bd21815
Revises: 6e6f4eaf5428
Create Date: 2026-12-06 18:15:12.784832

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1373bd21815'
down_revision = '6e6f4eaf5428'
branch_labels = None
depends_on = None


def upgrade():
    # The ratings table: id, recipe_id, value, created_at, with the
    # CHECK constraint and the foreign key to recipes.id.
    #
    # Alembic's autogenerate also wanted to rewrite the TEXT columns on
    # recipes and users as String, to change the id columns to NOT NULL,
    # and to rebuild the recipes table to add the owner_id foreign key.
    # None of that belongs to this change - it is drift between the old
    # hand-written schema and the models - so it is left out. This
    # migration only adds the new table.
    op.create_table('ratings',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('recipe_id', sa.Integer(), nullable=False),
    sa.Column('value', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.CheckConstraint('value >= 1 AND value <= 5', name='rating_value_between_1_and_5'),
    sa.ForeignKeyConstraint(['recipe_id'], ['recipes.id'], ),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    # Dropping the table removes the ratings with it. The recipes and
    # users tables were never touched here, so there is nothing to put
    # back.
    op.drop_table('ratings')
