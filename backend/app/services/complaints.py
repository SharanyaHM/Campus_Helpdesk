import secrets
from datetime import datetime, timezone
from app.extensions import db
from app.models import Complaint, ComplaintUpdate

def new_complaint_code():
    return f"CH-{datetime.now(timezone.utc):%y%m%d}-{secrets.token_hex(5).upper()}"

def update_status(complaint, admin, status, remarks):
    allowed={'Pending','In Progress','Resolved','Rejected'}
    if status not in allowed: raise ValueError('Invalid complaint status.')
    if not remarks or not remarks.strip(): raise ValueError('Please enter an administrative note.')
    old=complaint.status
    complaint.status=status
    db.session.add(ComplaintUpdate(complaint=complaint,admin_id=admin.id,previous_status=old,new_status=status,remarks=remarks.strip()))
    db.session.commit()
