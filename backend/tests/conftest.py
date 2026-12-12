import pytest
from app import create_app
from app.extensions import db
class TestConfig:
    TESTING=True
    SECRET_KEY='test-secret-key'
    SQLALCHEMY_DATABASE_URI='sqlite://'
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    WTF_CSRF_ENABLED=False
    UPLOAD_FOLDER='/tmp/campus-helpdesk-test-uploads'
    MAX_CONTENT_LENGTH=5*1024*1024
    SEED_ENABLED=False
@pytest.fixture()
def app():
    app=create_app(TestConfig)
    with app.app_context(): db.create_all()
    yield app
    with app.app_context(): db.session.remove(); db.drop_all()
@pytest.fixture()
def client(app): return app.test_client()
@pytest.fixture()
def users(app):
    from werkzeug.security import generate_password_hash
    from app.models import User
    from app.extensions import db
    s=User(name='Student One',email='s@example.com',student_id='S001',password_hash=generate_password_hash('Student@123'),role='student')
    a=User(name='Admin One',email='a@example.com',password_hash=generate_password_hash('Admin@123'),role='admin')
    db.session.add_all([s,a]);db.session.commit();return s,a
