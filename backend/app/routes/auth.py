from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_
from app.extensions import db
from app.models import User
from functools import wraps

auth_bp=Blueprint('auth',__name__)
def role_required(role):
    def deco(fn):
        @wraps(fn)
        def wrapped(*a,**kw):
            from flask import abort
            if not current_user.is_authenticated: return redirect(url_for('auth.admin_login' if role=='admin' else 'auth.student_login'))
            if current_user.role!=role: abort(403)
            return fn(*a,**kw)
        return wrapped
    return deco

@auth_bp.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); sid=request.form.get('student_id','').strip(); password=request.form.get('password',''); confirm=request.form.get('confirm_password','')
        errors=[]
        if len(name)<2: errors.append('Enter your full name.')
        if '@' not in email or '.' not in email.split('@')[-1]: errors.append('Enter a valid email address.')
        if len(sid)<3: errors.append('Enter a valid student ID.')
        if len(password)<8: errors.append('Password must contain at least 8 characters.')
        if password!=confirm: errors.append('Passwords do not match.')
        if User.query.filter(or_(User.email==email,User.student_id==sid)).first(): errors.append('Email or student ID is already registered.')
        if errors:
            for e in errors: flash(e,'danger')
        else:
            u=User(name=name,email=email,student_id=sid,password_hash=generate_password_hash(password),role='student')
            db.session.add(u); db.session.commit(); flash('Account created. Please sign in.','success'); return redirect(url_for('auth.student_login'))
    return render_template('auth/register.html')

@auth_bp.route('/student-login',methods=['GET','POST'])
def student_login(): return _login('student')
@auth_bp.route('/admin-login',methods=['GET','POST'])
def admin_login(): return _login('admin')
def _login(role):
    if current_user.is_authenticated: return redirect(url_for('main.index'))
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        user=User.query.filter_by(email=email,role=role).first()
        if user and check_password_hash(user.password_hash,password):
            login_user(user, remember=bool(request.form.get('remember'))); flash('Welcome back.','success')
            return redirect(url_for('admin.dashboard' if role=='admin' else 'student.dashboard'))
        flash('Invalid email or password.','danger')
    return render_template('auth/login.html',role=role)

@auth_bp.post('/logout')
def logout():
    logout_user(); flash('You have been signed out.','info'); return redirect(url_for('main.index'))
