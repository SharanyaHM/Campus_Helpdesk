"""Initial Campus Helpdesk schema."""
from alembic import op
import sqlalchemy as sa
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('name',sa.String(length=120),nullable=False),
        sa.Column('email',sa.String(length=255),nullable=False),
        sa.Column('student_id',sa.String(length=40),nullable=True),
        sa.Column('password_hash',sa.String(length=255),nullable=False),
        sa.Column('role',sa.String(length=20),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.CheckConstraint("role IN ('student','admin')",name='ck_users_role'))
    op.create_index('ix_users_email','users',['email'],unique=True)
    op.create_index('ix_users_student_id','users',['student_id'],unique=True)
    op.create_index('ix_users_role','users',['role'])
    op.create_table('complaints',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('complaint_id',sa.String(length=24),nullable=False),
        sa.Column('user_id',sa.Integer(),nullable=False),
        sa.Column('title',sa.String(length=160),nullable=False),
        sa.Column('category',sa.String(length=60),nullable=False),
        sa.Column('description',sa.Text(),nullable=False),
        sa.Column('location',sa.String(length=160),nullable=False),
        sa.Column('priority',sa.String(length=12),nullable=False),
        sa.Column('attachment_path',sa.String(length=255),nullable=True),
        sa.Column('status',sa.String(length=20),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.Column('updated_at',sa.DateTime(timezone=True),nullable=False),
        sa.CheckConstraint("priority IN ('Low','Medium','High')",name='ck_complaints_priority'),
        sa.CheckConstraint("status IN ('Pending','In Progress','Resolved','Rejected')",name='ck_complaints_status'),
        sa.ForeignKeyConstraint(['user_id'],['users.id'],ondelete='CASCADE'))
    for col,unique in [('complaint_id',True),('user_id',False),('category',False),('priority',False),('status',False)]:
        op.create_index(f'ix_complaints_{col}','complaints',[col],unique=unique)
    op.create_table('complaint_updates',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('complaint_id',sa.Integer(),nullable=False),
        sa.Column('admin_id',sa.Integer(),nullable=False),
        sa.Column('previous_status',sa.String(length=20),nullable=False),
        sa.Column('new_status',sa.String(length=20),nullable=False),
        sa.Column('remarks',sa.Text(),nullable=False),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.ForeignKeyConstraint(['complaint_id'],['complaints.id'],ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['admin_id'],['users.id'],ondelete='RESTRICT'))
    op.create_index('ix_complaint_updates_complaint_id','complaint_updates',['complaint_id'])

def downgrade():
    op.drop_index('ix_complaint_updates_complaint_id',table_name='complaint_updates')
    op.drop_table('complaint_updates')
    for col in ['status','priority','category','user_id','complaint_id']:
        op.drop_index(f'ix_complaints_{col}',table_name='complaints')
    op.drop_table('complaints')
    for col in ['role','student_id','email']:
        op.drop_index(f'ix_users_{col}',table_name='users')
    op.drop_table('users')
