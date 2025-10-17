# Task Manager API

A RESTful API for managing tasks with user authentication and authorization, built with Flask.

## Features

- **User Authentication**: JWT-based authentication with user registration and login
- **Task Management**: Full CRUD operations for tasks
- **Authorization**: Role-based access control (User/Admin)
- **Pagination**: Efficient data retrieval with pagination support
- **Filtering**: Search and filter tasks by completion status
- **API Documentation**: Interactive Swagger UI documentation
- **Comprehensive Testing**: Unit tests with high coverage
- **Admin Features**: Admin-only endpoints for user management

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get current user profile

### Tasks
- `GET /api/tasks` - Get all tasks (with pagination and filtering)
- `GET /api/tasks/{id}` - Get specific task
- `POST /api/tasks` - Create new task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

### Admin (Admin only)
- `GET /api/admin/users` - Get all users
- `PUT /api/admin/users/{id}/role` - Update user role

## Quick Start

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. **Navigate to project directory**
   ```bash
   cd task-manager-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional)**
   ```bash
   # Environment variables are optional - defaults are provided
   # The application will work without setting these
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`

### API Documentation

Visit `http://localhost:5000/api/docs` to access the interactive Swagger UI documentation.

## Usage Examples

### 1. Register a new user
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "password123"
  }'
```

### 3. Create a task (use the access_token from login)
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Learn Flask",
    "description": "Complete Flask tutorial",
    "completed": false
  }'
```

### 4. Get all tasks
```bash
curl -X GET http://localhost:5000/api/tasks \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Get tasks with filtering
```bash
# Get completed tasks only
curl -X GET "http://localhost:5000/api/tasks?completed=true" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Search tasks
curl -X GET "http://localhost:5000/api/tasks?search=Flask" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Pagination
curl -X GET "http://localhost:5000/api/tasks?page=2&per_page=5" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Update a task
```bash
curl -X PUT http://localhost:5000/api/tasks/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Learn Flask - Updated",
    "completed": true
  }'
```

### 7. Delete a task
```bash
curl -X DELETE http://localhost:5000/api/tasks/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Testing

### Run Unit Tests
```bash
# Run all tests
python -m pytest test_app.py -v

# Run tests with coverage
python -m pytest test_app.py --cov=app --cov-report=html

# Run specific test class
python -m pytest test_app.py::TestUserRegistration -v

# Run specific test
python -m pytest test_app.py::TestUserRegistration::test_register_success -v
```

### Test Coverage
The test suite covers:
- User registration and login
- Task CRUD operations
- Authentication and authorization
- Pagination and filtering
- Admin functionality
- Error handling
- Edge cases

## Database

The application uses SQLite by default (development) but can be configured for other databases:

### SQLite (Default)
```python
DATABASE_URL = 'sqlite:///task_manager.db'
```

### PostgreSQL
```python
DATABASE_URL = 'postgresql://username:password@localhost/taskmanager'
```

### MySQL
```python
DATABASE_URL = 'mysql://username:password@localhost/taskmanager'
```

## Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key for sessions
- `JWT_SECRET_KEY`: Secret key for JWT token signing
- `DATABASE_URL`: Database connection string
- `FLASK_ENV`: Set to 'production' for production deployment

### Default Configuration
- JWT token expires in 1 hour
- Tasks pagination: 10 items per page (max 100)
- Password minimum length: 6 characters
- Username minimum length: 3 characters

## Project Structure

```
task-manager-api/
├── app.py                 # Main Flask application
├── models.py              # Database models (User, Task)
├── routes.py              # API routes and endpoints
├── database.py            # Database configuration
├── config.py              # Application configuration
├── test_app.py            # Unit tests
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── static/
│   └── swagger.json      # API documentation
├── instance/             # Database files (created automatically)
│   └── task_manager.db   # SQLite database
└── venv/                 # Virtual environment
```

## API Response Format

### Success Response
```json
{
  "message": "Operation successful",
  "data": { ... }
}
```

### Error Response
```json
{
  "error": "Error message description"
}
```

### Pagination Response
```json
{
  "items": [...],
  "pagination": {
    "page": 1,
    "per_page": 10,
    "total": 25,
    "pages": 3,
    "has_next": true,
    "has_prev": false
  }
}
```

## Security Features

- **Password Hashing**: Uses Werkzeug's secure password hashing
- **JWT Authentication**: Secure token-based authentication
- **Input Validation**: Comprehensive validation for all inputs
- **SQL Injection Protection**: Uses SQLAlchemy ORM
- **CORS Support**: Configurable Cross-Origin Resource Sharing
- **Role-based Access**: Admin and user role separation

## Deployment

### Production Deployment

1. **Set environment variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-secure-secret-key
   export JWT_SECRET_KEY=your-secure-jwt-key
   export DATABASE_URL=postgresql://user:pass@host/dbname
   ```

2. **Use a production WSGI server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Use a reverse proxy** (Nginx recommended)

### Docker Deployment (Optional)

Create a `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please create an issue in the repository or contact the development team.

## Changelog

### Version 1.0.0
- Initial release
- User authentication with JWT
- Complete task CRUD operations
- Admin functionality
- Pagination and filtering
- Comprehensive test suite
- API documentation with Swagger
