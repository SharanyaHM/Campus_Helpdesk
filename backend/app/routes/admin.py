from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, send_from_directory, current_app
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models import Complaint, User
from app.routes.auth import role_required
from app.services.complaints import update_status
admin_bp=Blueprint('admin',__name__)
@admin_bp.get('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    q=Complaint.query
    return render_template('admin/dashboard.html',total=q.count(),pending=q.filter_by(status='Pending').count(),progress=q.filter_by(status='In Progress').count(),resolved=q.filter_by(status='Resolved').count(),high=q.filter_by(priority='High').count(),recent=q.order_by(Complaint.created_at.desc()).limit(8).all())
@admin_bp.get('/complaints')
@login_required
@role_required('admin')
def complaints():
    q=Complaint.query.join(User)
    status=request.args.get('status',''); category=request.args.get('category',''); priority=request.args.get('priority',''); term=request.args.get('q','').strip()
    if status in {'Pending','In Progress','Resolved','Rejected'}: q=q.filter(Complaint.status==status)
    if category: q=q.filter(Complaint.category==category)
    if priority in {'Low','Medium','High'}: q=q.filter(Complaint.priority==priority)
    if term: q=q.filter(or_(Complaint.complaint_id.ilike(f'%{term}%'),User.student_id.ilike(f'%{term}%'),Complaint.title.ilike(f'%{term}%')))
    return render_template('admin/complaints.html',complaints=q.order_by(Complaint.created_at.desc()).all(),status=status,category=category,priority=priority,term=term,categories=sorted({c.category for c in Complaint.query.all()}))
@admin_bp.route('/complaints/<complaint_id>',methods=['GET','POST'])
@login_required
@role_required('admin')
def complaint_detail(complaint_id):
    c=Complaint.query.filter_by(complaint_id=complaint_id).first_or_404()
    if request.method=='POST':
        try: update_status(c,current_user,request.form.get('status',''),request.form.get('remarks',''))
        except ValueError as e: flash(str(e),'danger')
        else: flash('Complaint status and audit history updated.','success'); return redirect(url_for('admin.complaint_detail',complaint_id=c.complaint_id))
    return render_template('admin/detail.html',complaint=c)

@admin_bp.get('/uploads/<complaint_id>')
@login_required
@role_required('admin')
def complaint_upload(complaint_id):
    c=Complaint.query.filter_by(complaint_id=complaint_id).first_or_404()
    if not c.attachment_path: abort(404)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'],c.attachment_path)
