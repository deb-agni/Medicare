
"""add user patient relationship

Revision ID: b77ab434a123
Revises: 564b9c87c5a0
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers
revision: str = 'b77ab434a123'
down_revision: Union[str, Sequence[str], None] = '564b9c87c5a0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add nullable user_id column
    op.add_column(
        'patients',
        sa.Column('user_id', sa.Integer(), nullable=True)
    )

    # Ensure one user can have at most one patient profile
    op.create_unique_constraint(
        'uq_patients_user_id',
        'patients',
        ['user_id']
    )

    # Connect patients.user_id to users.id
    op.create_foreign_key(
        'fk_patients_user_id_users',
        'patients',
        'users',
        ['user_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    # Remove foreign key
    op.drop_constraint(
        'fk_patients_user_id_users',
        'patients',
        type_='foreignkey'
    )

    # Remove unique constraint
    op.drop_constraint(
        'uq_patients_user_id',
        'patients',
        type_='unique'
    )

    # Remove user_id column
    op.drop_column('patients', 'user_id')
