def login(client,email,password,path):
    return client.post(path,data={'email':email,'password':password},follow_redirects=True)
def test_student_registration_and_login(client):
    response=client.post('/auth/register',data={'name':'Test Student','email':'new@example.com','student_id':'STU10','password':'StrongPass123','confirm_password':'StrongPass123'},follow_redirects=True)
    assert response.status_code==200
    assert b'Account created' in response.data
    assert login(client,'new@example.com','StrongPass123','/auth/student-login').status_code==200
    assert b'Welcome' in client.get('/student/dashboard').data
def test_student_submit_and_own_complaint_visibility(client,users):
    login(client,'s@example.com','Student@123','/auth/student-login')
    response=client.post('/student/complaints/new',data={'title':'Broken classroom fan','category':'Classroom Maintenance','description':'The fan is not working in our classroom since yesterday.','location':'Block A, Room 201','priority':'High'},follow_redirects=True)
    assert response.status_code==200 and b'CH-' in response.data
    assert b'Broken classroom fan' in client.get('/student/complaints').data
def test_student_cannot_open_another_students_complaint(client,users,app):
    from app.models import User,Complaint
    from app.extensions import db
    second=User(name='Other',email='other@example.com',student_id='S002',password_hash='x',role='student');db.session.add(second);db.session.commit()
    c=Complaint(complaint_id='CH-OTHER-1',user_id=second.id,title='Private issue',category='Other',description='A sufficiently long description here.',location='Quad',priority='Low');db.session.add(c);db.session.commit()
    login(client,'s@example.com','Student@123','/auth/student-login')
    assert client.get('/student/complaints/CH-OTHER-1').status_code==404
def test_admin_updates_status_and_student_sees_timeline(client,users):
    login(client,'s@example.com','Student@123','/auth/student-login')
    client.post('/student/complaints/new',data={'title':'Broken classroom fan','category':'Classroom Maintenance','description':'The fan is not working in our classroom since yesterday.','location':'Block A, Room 201','priority':'High'})
    from app.models import Complaint
    # Retrieve generated code through ORM via the app context.
    # There is one complaint for the test student.
    with client.application.app_context(): code=Complaint.query.first().complaint_id
    client.post('/auth/logout')
    login(client,'a@example.com','Admin@123','/auth/admin-login')
    response=client.post(f'/admin/complaints/{code}',data={'status':'In Progress','remarks':'Maintenance team has been assigned.'},follow_redirects=True)
    assert response.status_code==200 and b'updated' in response.data
    client.post('/auth/logout')
    login(client,'s@example.com','Student@123','/auth/student-login')
    response=client.get(f'/student/complaints/{code}')
    assert b'In Progress' in response.data and b'Maintenance team has been assigned.' in response.data
def test_role_protection(client,users):
    login(client,'s@example.com','Student@123','/auth/student-login')
    assert client.get('/admin/dashboard').status_code==403
def test_admin_login_does_not_accept_student_account(client,users):
    response=client.post('/auth/admin-login',data={'email':'s@example.com','password':'Student@123'},follow_redirects=True)
    assert b'Invalid email or password' in response.data

def test_invalid_complaint_is_rejected(client,users):
    login(client,'s@example.com','Student@123','/auth/student-login')
    response=client.post('/student/complaints/new',data={'title':'Bad','category':'Unknown','description':'tiny','location':'','priority':'Urgent'},follow_redirects=True)
    assert response.status_code==200
    assert b'Title must be between' in response.data
    assert b'Choose a valid category' in response.data

def test_admin_requires_remarks(client,users):
    login(client,'s@example.com','Student@123','/auth/student-login')
    client.post('/student/complaints/new',data={'title':'Broken classroom fan','category':'Classroom Maintenance','description':'The fan is not working in our classroom since yesterday.','location':'Block A, Room 201','priority':'High'})
    from app.models import Complaint
    with client.application.app_context(): code=Complaint.query.first().complaint_id
    client.post('/auth/logout')
    login(client,'a@example.com','Admin@123','/auth/admin-login')
    response=client.post(f'/admin/complaints/{code}',data={'status':'Resolved','remarks':''},follow_redirects=True)
    assert b'Please enter an administrative note' in response.data
