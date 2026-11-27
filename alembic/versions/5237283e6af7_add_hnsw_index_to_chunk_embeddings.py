"""add hnsw index to chunk embeddings

Revision ID: 5237283e6af7
Revises: 76971a199a1e
Create Date: 2026-11-25 17:52:23.804113

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '5237283e6af7'
down_revision: Union[str, Sequence[str], None] = '76971a199a1e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE INDEX ix_chunks_embedding_hnsw
            ON chunks
            USING hnsw (embedding vector_cosine_ops)
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS ix_chunks_embedding_hnsw
        """
    )
