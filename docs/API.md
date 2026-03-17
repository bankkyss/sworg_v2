# API Reference

## Generated API Endpoints

After SWORG-v2 generates your application, it will have the following REST API endpoints.

---

## Base URL

```
Development: http://localhost:8000
Production:  http://your-domain.com/api/v1
```

All endpoints are prefixed with `/api/v1`

---

## Authentication

### Register User

**POST** `/api/v1/auth/register`

Create a new user account.

**Request:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword123"
}
```

**Response:** `201 Created`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2026-03-17T10:30:00Z",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Errors:**
- `400 Bad Request` - Invalid input
- `409 Conflict` - Username or email already exists

---

### Login

**POST** `/api/v1/auth/login`

Authenticate user and receive JWT token.

**Request:**
```json
{
  "username": "john_doe",
  "password": "securepassword123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Errors:**
- `401 Unauthorized` - Invalid credentials

---

### Logout

**POST** `/api/v1/auth/logout`

Invalidate current session.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "message": "Successfully logged out"
}
```

---

### Get Current User

**GET** `/api/v1/auth/me`

Get current authenticated user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2026-03-17T10:30:00Z"
}
```

---

## Users

### Get Profile

**GET** `/api/v1/users/profile`

Get user profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "bio": "Software developer",
  "avatar_url": "https://example.com/avatar.jpg",
  "created_at": "2026-03-17T10:30:00Z",
  "updated_at": "2026-03-17T10:30:00Z"
}
```

---

### Update Profile

**PUT** `/api/v1/users/profile`

Update user profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "bio": "Senior Software Developer",
  "avatar_url": "https://example.com/new-avatar.jpg"
}
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "bio": "Senior Software Developer",
  "avatar_url": "https://example.com/new-avatar.jpg",
  "updated_at": "2026-03-17T11:00:00Z"
}
```

---

## Tasks

### List Tasks

**GET** `/api/v1/tasks`

Get all tasks for current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `status` (optional) - Filter by status: `todo`, `in_progress`, `done`
- `priority` (optional) - Filter by priority: `low`, `medium`, `high`
- `page` (optional) - Page number (default: 1)
- `limit` (optional) - Items per page (default: 20)

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "task-001",
      "title": "Complete project documentation",
      "description": "Write API documentation",
      "status": "in_progress",
      "priority": "high",
      "due_date": "2026-03-20",
      "project_id": "proj-001",
      "created_at": "2026-03-17T10:00:00Z",
      "updated_at": "2026-03-17T10:30:00Z"
    }
  ],
  "total": 15,
  "page": 1,
  "limit": 20,
  "pages": 1
}
```

---

### Create Task

**POST** `/api/v1/tasks`

Create a new task.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "title": "Complete project documentation",
  "description": "Write API documentation",
  "status": "todo",
  "priority": "high",
  "due_date": "2026-03-20",
  "project_id": "proj-001"
}
```

**Response:** `201 Created`
```json
{
  "id": "task-001",
  "title": "Complete project documentation",
  "description": "Write API documentation",
  "status": "todo",
  "priority": "high",
  "due_date": "2026-03-20",
  "project_id": "proj-001",
  "assignee_id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-03-17T10:00:00Z",
  "updated_at": "2026-03-17T10:00:00Z"
}
```

**Errors:**
- `400 Bad Request` - Invalid input
- `404 Not Found` - Project not found

---

### Get Task

**GET** `/api/v1/tasks/{task_id}`

Get task by ID.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "task-001",
  "title": "Complete project documentation",
  "description": "Write API documentation",
  "status": "in_progress",
  "priority": "high",
  "due_date": "2026-03-20",
  "project_id": "proj-001",
  "assignee_id": "550e8400-e29b-41d4-a716-446655440000",
  "comments": [
    {
      "id": "comment-001",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "content": "Working on this now",
      "created_at": "2026-03-17T10:30:00Z"
    }
  ],
  "attachments": [
    {
      "id": "attach-001",
      "filename": "spec.pdf",
      "url": "https://storage.example.com/spec.pdf",
      "uploaded_at": "2026-03-17T10:35:00Z"
    }
  ],
  "created_at": "2026-03-17T10:00:00Z",
  "updated_at": "2026-03-17T10:30:00Z"
}
```

**Errors:**
- `404 Not Found` - Task not found
- `403 Forbidden` - Not authorized to view this task

---

### Update Task

**PUT** `/api/v1/tasks/{task_id}`

Update task.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "title": "Complete project documentation",
  "description": "Write API and README documentation",
  "status": "done",
  "priority": "high",
  "due_date": "2026-03-20"
}
```

**Response:** `200 OK`
```json
{
  "id": "task-001",
  "title": "Complete project documentation",
  "description": "Write API and README documentation",
  "status": "done",
  "priority": "high",
  "due_date": "2026-03-20",
  "updated_at": "2026-03-17T11:00:00Z"
}
```

**Errors:**
- `404 Not Found` - Task not found
- `403 Forbidden` - Not authorized to update this task

---

### Delete Task

**DELETE** `/api/v1/tasks/{task_id}`

Delete task.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

**Errors:**
- `404 Not Found` - Task not found
- `403 Forbidden` - Not authorized to delete this task

---

## Projects

### List Projects

**GET** `/api/v1/projects`

Get all projects for current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `status` (optional) - Filter by status: `active`, `completed`, `archived`
- `page` (optional) - Page number
- `limit` (optional) - Items per page

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "proj-001",
      "name": "Website Redesign",
      "description": "Redesign company website",
      "status": "active",
      "owner_id": "550e8400-e29b-41d4-a716-446655440000",
      "members": [
        {
          "user_id": "550e8400-e29b-41d4-a716-446655440000",
          "role": "owner"
        },
        {
          "user_id": "660e8400-e29b-41d4-a716-446655440001",
          "role": "member"
        }
      ],
      "task_count": 15,
      "completed_task_count": 8,
      "created_at": "2026-03-01T10:00:00Z",
      "updated_at": "2026-03-17T10:00:00Z"
    }
  ],
  "total": 5,
  "page": 1,
  "limit": 20
}
```

---

### Create Project

**POST** `/api/v1/projects`

Create a new project.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "name": "Website Redesign",
  "description": "Redesign company website",
  "status": "active"
}
```

**Response:** `201 Created`
```json
{
  "id": "proj-001",
  "name": "Website Redesign",
  "description": "Redesign company website",
  "status": "active",
  "owner_id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-03-17T10:00:00Z",
  "updated_at": "2026-03-17T10:00:00Z"
}
```

---

### Get Project

**GET** `/api/v1/projects/{project_id}`

Get project details.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "proj-001",
  "name": "Website Redesign",
  "description": "Redesign company website",
  "status": "active",
  "owner_id": "550e8400-e29b-41d4-a716-446655440000",
  "members": [
    {
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "username": "john_doe",
      "role": "owner"
    }
  ],
  "tasks": [
    {
      "id": "task-001",
      "title": "Complete project documentation",
      "status": "done"
    }
  ],
  "created_at": "2026-03-01T10:00:00Z",
  "updated_at": "2026-03-17T10:00:00Z"
}
```

---

### Update Project

**PUT** `/api/v1/projects/{project_id}`

Update project.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "name": "Website Redesign v2",
  "description": "Complete redesign with new branding",
  "status": "active"
}
```

**Response:** `200 OK`

---

### Delete Project

**DELETE** `/api/v1/projects/{project_id}`

Delete project.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

---

### Add Member to Project

**POST** `/api/v1/projects/{project_id}/members`

Add a member to the project.

**Headers:**
```
Authorization: Bearer <token>
```

**Request:**
```json
{
  "user_id": "660e8400-e29b-41d4-a716-446655440001",
  "role": "member"
}
```

**Response:** `201 Created`

**Errors:**
- `404 Not Found` - Project or user not found
- `403 Forbidden` - Not authorized (only owner can add members)
- `409 Conflict` - User already a member

---

### Remove Member from Project

**DELETE** `/api/v1/projects/{project_id}/members/{user_id}`

Remove a member from the project.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

---

## Notifications

### List Notifications

**GET** `/api/v1/notifications`

Get all notifications for current user.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `unread` (optional) - Filter unread only: `true`/`false`
- `type` (optional) - Filter by type: `task_assigned`, `task_updated`, `mention`
- `page` (optional) - Page number
- `limit` (optional) - Items per page

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": "notif-001",
      "type": "task_assigned",
      "title": "Task Assigned",
      "message": "You were assigned to 'Complete documentation'",
      "read": false,
      "related_task_id": "task-001",
      "created_at": "2026-03-17T10:00:00Z"
    }
  ],
  "unread_count": 3,
  "total": 15,
  "page": 1,
  "limit": 20
}
```

---

### Mark Notification as Read

**PUT** `/api/v1/notifications/{notification_id}/read`

Mark notification as read.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "id": "notif-001",
  "read": true,
  "read_at": "2026-03-17T11:00:00Z"
}
```

---

### Mark All Notifications as Read

**PUT** `/api/v1/notifications/read-all`

Mark all notifications as read.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "marked_count": 5
}
```

---

### Delete Notification

**DELETE** `/api/v1/notifications/{notification_id}`

Delete notification.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

---

## Error Responses

### Standard Error Format

All errors follow this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input data |
| `AUTHENTICATION_REQUIRED` | 401 | Missing or invalid token |
| `AUTHORIZATION_FAILED` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource conflict |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |
| `INTERNAL_ERROR` | 500 | Server error |

### Example Error Response

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": [
      {
        "field": "email",
        "message": "Invalid email format"
      },
      {
        "field": "password",
        "message": "Password must be at least 8 characters"
      }
    ]
  }
}
```

---

## Rate Limiting

### Limits

| Endpoint Type | Limit |
|---------------|-------|
| Authentication | 10 requests/minute |
| Read Operations | 100 requests/minute |
| Write Operations | 30 requests/minute |

### Rate Limit Headers

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1647518400
```

### Rate Limit Exceeded Response

```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests. Please try again later.",
    "details": {
      "retry_after": 60
    }
  }
}
```

---

## Pagination

### Request Parameters

```
GET /api/v1/tasks?page=2&limit=20
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `page` | 1 | Page number |
| `limit` | 20 | Items per page (max: 100) |

### Response Format

```json
{
  "items": [...],
  "total": 150,
  "page": 2,
  "limit": 20,
  "pages": 8
}
```

---

## OpenAPI/Swagger Documentation

The generated application includes interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## Code Examples

### Python (requests)

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Register
response = requests.post(
    f"{BASE_URL}/auth/register",
    json={
        "username": "john_doe",
        "email": "john@example.com",
        "password": "securepassword123"
    }
)
token = response.json()["access_token"]

# Create task
headers = {"Authorization": f"Bearer {token}"}
response = requests.post(
    f"{BASE_URL}/tasks",
    headers=headers,
    json={
        "title": "Complete documentation",
        "priority": "high"
    }
)
task = response.json()
print(f"Created task: {task['id']}")

# Get tasks
response = requests.get(f"{BASE_URL}/tasks", headers=headers)
tasks = response.json()["items"]
print(f"Total tasks: {len(tasks)}")
```

### JavaScript (fetch)

```javascript
const BASE_URL = 'http://localhost:8000/api/v1';

// Login
const loginResponse = await fetch(`${BASE_URL}/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'john_doe',
    password: 'securepassword123'
  })
});
const { access_token } = await loginResponse.json();

// Create task
const taskResponse = await fetch(`${BASE_URL}/tasks`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${access_token}`
  },
  body: JSON.stringify({
    title: 'Complete documentation',
    priority: 'high'
  })
});
const task = await taskResponse.json();
console.log(`Created task: ${task.id}`);
```

### cURL

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123"}'

# Create task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"title":"Complete documentation","priority":"high"}'

# Get tasks
curl -X GET http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Webhooks (Future)

Webhooks are planned for future releases to notify external services of events.

### Supported Events (Planned)

- `task.created`
- `task.updated`
- `task.deleted`
- `user.created`
- `project.created`

### Webhook Payload Example

```json
{
  "event": "task.created",
  "timestamp": "2026-03-17T10:00:00Z",
  "data": {
    "id": "task-001",
    "title": "Complete documentation",
    "assignee_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

---

## Changelog

### v1.0 (March 2026)

- Initial API release
- Authentication endpoints
- CRUD for Tasks, Projects, Notifications
- Pagination support
- Rate limiting

---

## Support

For API support, contact:
- Email: api-support@example.com
- Documentation: https://docs.example.com/api
