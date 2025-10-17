import pytest
import json
from app import app, db
from models import User, Task
from flask_jwt_extended import create_access_token

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'test-secret'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()

@pytest.fixture
def auth_headers(client):
    """Create authenticated user and return headers"""
    # Create test user
    user = User(username='testuser', email='test@example.com')
    user.set_password('testpass123')
    db.session.add(user)
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=user.id)
    
    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

@pytest.fixture
def admin_headers(client):
    """Create admin user and return headers"""
    # Create admin user
    admin = User(username='admin', email='admin@example.com', role='admin')
    admin.set_password('adminpass123')
    db.session.add(admin)
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=admin.id)
    
    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

class TestUserRegistration:
    """Test user registration endpoints"""
    
    def test_register_success(self, client):
        """Test successful user registration"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/register', 
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'User registered successfully'
        assert 'user' in data
        assert data['user']['username'] == 'newuser'
    
    def test_register_missing_fields(self, client):
        """Test registration with missing fields"""
        data = {
            'username': 'newuser'
            # Missing email and password
        }
        
        response = client.post('/api/auth/register',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_register_duplicate_username(self, client):
        """Test registration with duplicate username"""
        # Create first user
        user1 = User(username='existinguser', email='user1@example.com')
        user1.set_password('password123')
        db.session.add(user1)
        db.session.commit()
        
        # Try to create user with same username
        data = {
            'username': 'existinguser',
            'email': 'user2@example.com',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/register',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 409
        data = json.loads(response.data)
        assert 'Username already exists' in data['error']
    
    def test_register_invalid_email(self, client):
        """Test registration with invalid email"""
        data = {
            'username': 'newuser',
            'email': 'invalid-email',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/register',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid email format' in data['error']

class TestUserLogin:
    """Test user login endpoints"""
    
    def test_login_success(self, client):
        """Test successful login"""
        # Create test user
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        data = {
            'username': 'testuser',
            'password': 'password123'
        }
        
        response = client.post('/api/auth/login',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Login successful'
        assert 'access_token' in data
        assert 'user' in data
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        data = {
            'username': 'nonexistent',
            'password': 'wrongpassword'
        }
        
        response = client.post('/api/auth/login',
                             data=json.dumps(data),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Invalid credentials' in data['error']

class TestTaskCRUD:
    """Test task CRUD operations"""
    
    def test_create_task_success(self, client, auth_headers):
        """Test successful task creation"""
        data = {
            'title': 'Test Task',
            'description': 'This is a test task',
            'completed': False
        }
        
        response = client.post('/api/tasks',
                             data=json.dumps(data),
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'Task created successfully'
        assert 'task' in data
        assert data['task']['title'] == 'Test Task'
    
    def test_create_task_missing_title(self, client, auth_headers):
        """Test task creation without title"""
        data = {
            'description': 'Task without title'
        }
        
        response = client.post('/api/tasks',
                             data=json.dumps(data),
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Title is required' in data['error']
    
    def test_get_tasks_empty(self, client, auth_headers):
        """Test getting tasks when none exist"""
        response = client.get('/api/tasks', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['tasks'] == []
        assert 'pagination' in data
    
    def test_get_tasks_with_data(self, client, auth_headers):
        """Test getting tasks when data exists"""
        # Get user ID from token
        user_id = User.query.filter_by(username='testuser').first().id
        
        # Create test tasks
        task1 = Task(title='Task 1', description='First task', user_id=user_id)
        task2 = Task(title='Task 2', description='Second task', user_id=user_id, completed=True)
        db.session.add_all([task1, task2])
        db.session.commit()
        
        response = client.get('/api/tasks', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 2
        assert data['pagination']['total'] == 2
    
    def test_get_task_by_id(self, client, auth_headers):
        """Test getting specific task by ID"""
        # Get user ID and create task
        user_id = User.query.filter_by(username='testuser').first().id
        task = Task(title='Specific Task', description='Task to find', user_id=user_id)
        db.session.add(task)
        db.session.commit()
        
        response = client.get(f'/api/tasks/{task.id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['task']['title'] == 'Specific Task'
        assert data['task']['id'] == task.id
    
    def test_get_task_not_found(self, client, auth_headers):
        """Test getting non-existent task"""
        response = client.get('/api/tasks/99999', headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_update_task_success(self, client, auth_headers):
        """Test successful task update"""
        # Create task
        user_id = User.query.filter_by(username='testuser').first().id
        task = Task(title='Original Title', description='Original description', user_id=user_id)
        db.session.add(task)
        db.session.commit()
        
        # Update task
        data = {
            'title': 'Updated Title',
            'description': 'Updated description',
            'completed': True
        }
        
        response = client.put(f'/api/tasks/{task.id}',
                            data=json.dumps(data),
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Task updated successfully'
        assert data['task']['title'] == 'Updated Title'
        assert data['task']['completed'] == True
    
    def test_delete_task_success(self, client, auth_headers):
        """Test successful task deletion"""
        # Create task
        user_id = User.query.filter_by(username='testuser').first().id
        task = Task(title='Task to Delete', description='This will be deleted', user_id=user_id)
        db.session.add(task)
        db.session.commit()
        task_id = task.id
        
        # Delete task
        response = client.delete(f'/api/tasks/{task_id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Task deleted successfully'
        
        # Verify task is deleted
        assert db.session.get(Task, task_id) is None
    
    def test_unauthorized_access(self, client):
        """Test accessing protected endpoints without authentication"""
        response = client.get('/api/tasks')
        assert response.status_code == 401  # JWT missing - Flask-JWT-Extended returns 401
    
    def test_access_other_user_task(self, client, auth_headers):
        """Test accessing another user's task"""
        # Create another user and task
        other_user = User(username='otheruser', email='other@example.com')
        other_user.set_password('password123')
        db.session.add(other_user)
        db.session.commit()
        
        other_task = Task(title='Other Task', description='Not mine', user_id=other_user.id)
        db.session.add(other_task)
        db.session.commit()
        
        # Try to access other user's task
        response = client.get(f'/api/tasks/{other_task.id}', headers=auth_headers)
        assert response.status_code == 403

class TestTaskFiltering:
    """Test task filtering and pagination"""
    
    def test_filter_by_completed(self, client, auth_headers):
        """Test filtering tasks by completion status"""
        user_id = User.query.filter_by(username='testuser').first().id
        
        # Create completed and incomplete tasks
        task1 = Task(title='Completed Task', user_id=user_id, completed=True)
        task2 = Task(title='Incomplete Task', user_id=user_id, completed=False)
        db.session.add_all([task1, task2])
        db.session.commit()
        
        # Filter completed tasks
        response = client.get('/api/tasks?completed=true', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 1
        assert data['tasks'][0]['completed'] == True
        
        # Filter incomplete tasks
        response = client.get('/api/tasks?completed=false', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 1
        assert data['tasks'][0]['completed'] == False
    
    def test_search_tasks(self, client, auth_headers):
        """Test searching tasks by title or description"""
        user_id = User.query.filter_by(username='testuser').first().id
        
        # Create tasks with different content
        task1 = Task(title='Python Task', description='Learn Python', user_id=user_id)
        task2 = Task(title='JavaScript Task', description='Learn JavaScript', user_id=user_id)
        task3 = Task(title='Database Task', description='Learn SQL', user_id=user_id)
        db.session.add_all([task1, task2, task3])
        db.session.commit()
        
        # Search by title
        response = client.get('/api/tasks?search=Python', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 1
        assert 'Python' in data['tasks'][0]['title']
        
        # Search by description
        response = client.get('/api/tasks?search=JavaScript', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 1
        assert 'JavaScript' in data['tasks'][0]['description']
    
    def test_pagination(self, client, auth_headers):
        """Test task pagination"""
        user_id = User.query.filter_by(username='testuser').first().id
        
        # Create 15 tasks
        tasks = []
        for i in range(15):
            task = Task(title=f'Task {i}', user_id=user_id)
            tasks.append(task)
        db.session.add_all(tasks)
        db.session.commit()
        
        # Test first page
        response = client.get('/api/tasks?page=1&per_page=10', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 10
        assert data['pagination']['page'] == 1
        assert data['pagination']['has_next'] == True
        
        # Test second page
        response = client.get('/api/tasks?page=2&per_page=10', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['tasks']) == 5
        assert data['pagination']['page'] == 2
        assert data['pagination']['has_next'] == False

class TestAdminFeatures:
    """Test admin-only features"""
    
    def test_admin_get_all_users(self, client, admin_headers):
        """Test admin getting all users"""
        # Create some users
        user1 = User(username='user1', email='user1@example.com')
        user1.set_password('password123')
        user2 = User(username='user2', email='user2@example.com')
        user2.set_password('password123')
        db.session.add_all([user1, user2])
        db.session.commit()
        
        response = client.get('/api/admin/users', headers=admin_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['users']) >= 3  # At least admin, user1, user2
    
    def test_admin_update_user_role(self, client, admin_headers):
        """Test admin updating user role"""
        # Create regular user
        user = User(username='regularuser', email='regular@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        # Update role to admin
        data = {'role': 'admin'}
        response = client.put(f'/api/admin/users/{user.id}/role',
                            data=json.dumps(data),
                            headers=admin_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['role'] == 'admin'
    
    def test_regular_user_admin_access(self, client, auth_headers):
        """Test regular user trying to access admin endpoints"""
        response = client.get('/api/admin/users', headers=auth_headers)
        assert response.status_code == 403
        
        data = json.loads(response.data)
        assert 'Admin access required' in data['error']

if __name__ == '__main__':
    pytest.main([__file__])
