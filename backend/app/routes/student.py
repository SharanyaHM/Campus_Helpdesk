import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, abort, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import Complaint
from app.services.complaints import new_complaint_code
from app.routes.auth import role_required
student_bp=Blueprint('student',__name__)
CATEGORIES=['Classroom Maintenance','Laboratory Equipment','Wi-Fi and Internet','Electrical','Water Supply','Hostel','Library Facilities','Sanitation and Cleanliness','Other']
ALLOWED_EXT={'png','jpg','jpeg','webp'}
def valid_file(f): return f and '.' in f.filename and f.filename.rsplit('.',1)[1].lower() in ALLOWED_EXT

@student_bp.get('/dashboard')
@login_required
@role_required('student')
def dashboard():
    q=Complaint.query.filter_by(user_id=current_user.id)
    return render_template('student/dashboard.html',total=q.count(),pending=q.filter_by(status='Pending').count(),progress=q.filter_by(status='In Progress').count(),resolved=q.filter_by(status='Resolved').count(),recent=q.order_by(Complaint.created_at.desc()).limit(5).all())

@student_bp.route('/complaints/new',methods=['GET','POST'])
@login_required
@role_required('student')
def new_complaint():
    if request.method=='POST':
        title=request.form.get('title','').strip(); category=request.form.get('category',''); description=request.form.get('description','').strip(); location=request.form.get('location','').strip(); priority=request.form.get('priority','')
        errors=[]
        if not 5<=len(title)<=160: errors.append('Title must be between 5 and 160 characters.')
        if category not in CATEGORIES: errors.append('Choose a valid category.')
        if len(description)<15: errors.append('Description must be at least 15 characters.')
        if not location or len(location)>160: errors.append('Enter a valid campus location.')
        if priority not in {'Low','Medium','High'}: errors.append('Choose a valid priority.')
        upload=request.files.get('attachment'); filename=None
        if upload and upload.filename:
            if not valid_file(upload): errors.append('Attachment must be PNG, JPG, JPEG or WEBP.')
            else:
                filename=secure_filename(upload.filename)
                filename=f"{new_complaint_code()}_{filename}"
        if errors:
            for e in errors: flash(e,'danger')
        else:
            c=Complaint(complaint_id=new_complaint_code(),user_id=current_user.id,title=title,category=category,description=description,location=location,priority=priority,attachment_path=filename,status='Pending')
            db.session.add(c); db.session.commit()
            if filename: upload.save(os.path.join(current_app.config['UPLOAD_FOLDER'],filename))
            flash(f'Complaint {c.complaint_id} submitted successfully.','success'); return redirect(url_for('student.complaint_detail',complaint_id=c.complaint_id))
    return render_template('student/new_complaint.html',categories=CATEGORIES)

@student_bp.get('/complaints')
@login_required
@role_required('student')
def complaints():
    status=request.args.get('status','')
    q=Complaint.query.filter_by(user_id=current_user.id)
    if status in {'Pending','In Progress','Resolved','Rejected'}: q=q.filter_by(status=status)
    return render_template('student/complaints.html',complaints=q.order_by(Complaint.created_at.desc()).all(),status=status)

@student_bp.get('/complaints/<complaint_id>')
@login_required
@role_required('student')
def complaint_detail(complaint_id):
    c=Complaint.query.filter_by(complaint_id=complaint_id,user_id=current_user.id).first_or_404()
    return render_template('student/detail.html',complaint=c)

@student_bp.get('/uploads/<path:filename>')
@login_required
@role_required('student')
def own_upload(filename):
    c=Complaint.query.filter_by(user_id=current_user.id,attachment_path=filename).first_or_404()
    return send_from_directory(current_app.config['UPLOAD_FOLDER'],c.attachment_path)
