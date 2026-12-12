from app.extensions import db
from flask_login import UserMixin
from datetime import datetime, timezone

def utcnow(): return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    __tablename__='users'
    __table_args__=(db.CheckConstraint("role IN ('student','admin')",name='ck_users_role'),)
    id=db.Column(db.Integer, primary_key=True)
    name=db.Column(db.String(120), nullable=False)
    email=db.Column(db.String(255), unique=True, nullable=False, index=True)
    student_id=db.Column(db.String(40), unique=True, nullable=True, index=True)
    password_hash=db.Column(db.String(255), nullable=False)
    role=db.Column(db.String(20), nullable=False, default='student', index=True)
    created_at=db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    complaints=db.relationship('Complaint', back_populates='student', cascade='all, delete-orphan')
    def is_admin(self): return self.role=='admin'

class Complaint(db.Model):
    __tablename__='complaints'
    __table_args__=(db.CheckConstraint("priority IN ('Low','Medium','High')",name='ck_complaints_priority'),db.CheckConstraint("status IN ('Pending','In Progress','Resolved','Rejected')",name='ck_complaints_status'))
    id=db.Column(db.Integer, primary_key=True)
    complaint_id=db.Column(db.String(24), unique=True, nullable=False, index=True)
    user_id=db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    title=db.Column(db.String(160), nullable=False)
    category=db.Column(db.String(60), nullable=False, index=True)
    description=db.Column(db.Text, nullable=False)
    location=db.Column(db.String(160), nullable=False)
    priority=db.Column(db.String(12), nullable=False, default='Medium', index=True)
    attachment_path=db.Column(db.String(255))
    status=db.Column(db.String(20), nullable=False, default='Pending', index=True)
    created_at=db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at=db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    student=db.relationship('User', back_populates='complaints')
    updates=db.relationship('ComplaintUpdate', back_populates='complaint', cascade='all, delete-orphan', order_by='ComplaintUpdate.created_at')

class ComplaintUpdate(db.Model):
    __tablename__='complaint_updates'
    id=db.Column(db.Integer, primary_key=True)
    complaint_id=db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), nullable=False, index=True)
    admin_id=db.Column(db.Integer, db.ForeignKey('users.id', ondelete='RESTRICT'), nullable=False)
    previous_status=db.Column(db.String(20), nullable=False)
    new_status=db.Column(db.String(20), nullable=False)
    remarks=db.Column(db.Text, nullable=False)
    created_at=db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    complaint=db.relationship('Complaint', back_populates='updates')
    admin=db.relationship('User')
