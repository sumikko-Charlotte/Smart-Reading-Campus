"""activity rules, waitlist, checkin code, reader type

组会要求落地：
- 活动来源范围 scope（馆内 internal / 社会阅读推广 social）
- 候补机制 allow_waitlist + waitlist_count（名额满自动候补，释放名额自动递补）
- 扫码签到 checkin_code（主办方生成签到码，参与者凭码签到）
- 签退后台可配 checkout_enabled（关闭时签到即视为完成）
- 读者身份 reader_type（师生统一为读者，与权限角色 role 正交，暂不参与权限判断）

Revision ID: c3d5e7f9a1b2
Revises: b7c41d9e2a10
Create Date: 2026-12-02
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c3d5e7f9a1b2'
down_revision: Union[str, None] = 'b7c41d9e2a10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('activities', schema=None) as batch_op:
        batch_op.add_column(sa.Column('scope', sa.String(length=16), server_default='internal', nullable=False))
        batch_op.create_index('ix_activities_scope', ['scope'])
        batch_op.add_column(sa.Column('allow_waitlist', sa.Boolean(), server_default='1', nullable=False))
        batch_op.add_column(sa.Column('waitlist_count', sa.Integer(), server_default='0', nullable=False))
        batch_op.add_column(sa.Column('checkin_code', sa.String(length=16), server_default='', nullable=False))
        batch_op.add_column(sa.Column('checkout_enabled', sa.Boolean(), server_default='1', nullable=False))

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('reader_type', sa.String(length=16), server_default='student', nullable=False))


def downgrade() -> None:
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('reader_type')

    with op.batch_alter_table('activities', schema=None) as batch_op:
        batch_op.drop_column('checkout_enabled')
        batch_op.drop_column('checkin_code')
        batch_op.drop_column('waitlist_count')
        batch_op.drop_column('allow_waitlist')
        batch_op.drop_index('ix_activities_scope')
        batch_op.drop_column('scope')
