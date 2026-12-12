import os
from flask import Flask, render_template
from config import Config
from app.extensions import db, login_manager, migrate, csrf

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    db.init_app(app); login_manager.init_app(app); migrate.init_app(app, db); csrf.init_app(app)
    from app.models import User, Complaint, ComplaintUpdate
    from app.routes.auth import auth_bp
    from app.routes.student import student_bp
    from app.routes.admin import admin_bp
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    @app.errorhandler(403)
    def forbidden(_): return render_template('error.html', code=403, message='You do not have permission to access this page.'), 403
    @app.errorhandler(404)
    def not_found(_): return render_template('error.html', code=404, message='The page you requested could not be found.'), 404
    @app.errorhandler(413)
    def too_large(_): return render_template('error.html', code=413, message='The uploaded file is too large.'), 413
    @app.cli.command('seed')
    def seed():
        """Create explicit development demo accounts and sample complaints."""
        from werkzeug.security import generate_password_hash
        if not app.config.get('SEED_ENABLED', False):
            print('Set SEED_ENABLED=true to enable development seed data.'); return
        admin = User.query.filter_by(email='admin@campus.local').first()
        if not admin:
            admin=User(name='Campus Admin',email='admin@campus.local',password_hash=generate_password_hash('Admin@12345'),role='admin')
            db.session.add(admin)
        student = User.query.filter_by(email='student@campus.local').first()
        if not student:
            student=User(name='Demo Student',email='student@campus.local',student_id='DEMO001',password_hash=generate_password_hash('Student@12345'),role='student')
            db.session.add(student)
        db.session.commit()
        if not Complaint.query.filter_by(user_id=student.id).first():
            c=Complaint(complaint_id='CH-DEMO-0001',user_id=student.id,title='Wi-Fi not working',category='Wi-Fi and Internet',description='The network connection is unavailable in the study area.',location='Library',priority='Medium',status='Pending')
            db.session.add(c); db.session.commit()
        print('Seed complete. Demo credentials are documented in README.md; change them immediately.')
    return app
