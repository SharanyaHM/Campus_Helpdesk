from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask import request, redirect, url_for
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

db=SQLAlchemy()
login_manager=LoginManager()
login_manager.login_view='auth.student_login'
login_manager.login_message_category='warning'
migrate=Migrate()
csrf=CSRFProtect()

@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return db.session.get(User, int(user_id))

@login_manager.unauthorized_handler
def handle_unauthorized():
    if request.blueprint == 'admin':
        return redirect(url_for('auth.admin_login'))
    return redirect(url_for('auth.student_login'))
