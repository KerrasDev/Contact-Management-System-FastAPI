# 📇 Contact Management System

A **comprehensive, production-ready** contact management system built in **Python**, featuring both a **FastAPI RESTful API** and an interactive **Command-Line Interface**. Designed with **clean architecture** and **separation of concerns** to ensure maintainability, scalability, and enterprise-grade quality.

---

## 🧠 Overview

This project provides a complete solution for managing personal or business contacts through **multiple interfaces**:

- **RESTful API** - High-performance FastAPI server with automatic documentation
- **CLI Interface** - Rich-powered terminal UI with interactive menus and tables
- **Dual Search Modes** - Standard SQL search and intelligent fuzzy matching
- **Layered Architecture** - Clean separation between API/UI, business logic, and data layers

The system supports full CRUD operations with robust validation, persistent SQLite storage, and comprehensive test coverage.

---

## ✨ Key Features

### Core Functionality

- **Dual Interface Support** — FastAPI REST API + Rich CLI
- **Complete CRUD Operations** — Create, Read, Update, Delete with validation
- **Smart Search** — SQL-based search and fuzzy string matching with relevance scoring
- **Pagination** — Efficiently browse large contact lists
- **Data Validation** — Pydantic models with custom validation rules
- **Persistent Storage** — SQLite database with optimized indexes

### Developer Experience

- **Clean Architecture** — Layered design with clear separation of concerns
- **Type Safety** — Full type hints throughout the codebase
- **Comprehensive Testing** — High test coverage with pytest
- **API Documentation** — Auto-generated interactive docs with FastAPI
- **Logging System** — Configurable logging for debugging and monitoring
- **Configuration Management** — Centralized settings with environment variable support

---

## 🏗️ System Architecture

### Layered Design

|Layer|Location|Responsibility|
|:--|:--|:--|
|**Presentation**|`api/`, `ui/`|FastAPI endpoints and CLI interface|
|**Business Logic**|`services/`|Contact operations, validation, search|
|**Data Access**|`database/`|Repository pattern, database operations|
|**Data Model**|`models/`|Contact structure with validation|
|**Configuration**|`config/`|Application settings and constants|
|**Utilities**|`utils/`|Logging and shared helpers|

### Data Flow

```
API Client / CLI User
        ↓
   API / UI Layer
        ↓
   Service Layer (business rules, fuzzy search, validation)
        ↓
   Database Layer (CRUD operations, SQL queries)
        ↓
   SQLite Database (persistent storage)
```

---

## 🧱 Project Structure

```
contact_management_system/
│
├── api/
│   └── api_contact.py           # FastAPI routes and endpoints
│
├── ui/
│   └── cli.py                   # Rich-powered CLI interface
│
├── config/
│   ├── __init__.py
│   └── settings.py              # Configuration constants
│
├── models/
│   ├── __init__.py
│   └── contact.py               # Contact dataclass with Pydantic validation
│
├── database/
│   ├── __init__.py
│   └── db_manager.py            # Repository pattern implementation
│
├── services/
│   ├── __init__.py
│   └── contact_service.py       # Business logic layer
│
├── utils/
│   ├── __init__.py
│   └── logger.py                # Logging configuration
│
├── tests/
│   ├── test_models.py           # Model validation tests
│   ├── test_database.py         # Database operation tests
│   ├── test_services.py         # Business logic tests
│   └── test_api.py              # API endpoint tests
│
├── main.py                      # FastAPI application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # Project documentation
```

---

## ⚙️ Installation Guide

### Prerequisites

- Python 3.8 or higher
- pip and venv

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd contact_management_system
```

### Step 2: Create Virtual Environment

**Windows:**

```bash
python -m venv venv
.\venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔧 Requirements

**requirements.txt**

```txt
# Web Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0

# Data Validation
pydantic==2.4.2
pydantic-settings==2.0.3

# CLI Interface
rich==13.7.0

# Fuzzy Search
thefuzz==0.20.0
python-Levenshtein==0.23.0

# Testing
pytest==7.4.3
pytest-mock==3.12.0

# Code Quality
flake8==6.1.0
autopep8==2.0.4

# Note: SQLite3 comes pre-installed with Python
```

---

## 🎯 How to Use

### Running the REST API

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

The API will be available at:

- **API Base URL**: `http://127.0.0.1:8000`
- **Interactive Docs**: `http://127.0.0.1:8000/docs`
- **Alternative Docs**: `http://127.0.0.1:8000/redoc`

### Using the Command-Line Interface

Start the CLI:

```bash
python ui/cli.py
```

You'll see an interactive menu:

```
╭─────────────────────────────────────────╮
│   CONTACT MANAGEMENT SYSTEM             │
╰─────────────────────────────────────────╯

1. Add New Contact
2. View All Contacts
3. Search Contacts
4. Update Contact
5. Delete Contact
6. Exit

Enter your choice (1-6): 
```

---

## 📡 API Documentation

### Base URL

```
http://127.0.0.1:8000
```

### Endpoints

#### **POST** `/contacts/` - Create Contact

**Request Body:**

```json
{
  "name": "John Doe",
  "phone": "+1-555-0123",
  "email": "john@example.com",
  "address": "123 Main St"
}
```

**Response (201):**

```json
{
  "id": 1,
  "name": "John Doe",
  "phone": "+1-555-0123",
  "email": "john@example.com",
  "address": "123 Main St",
  "created_at": "2025-11-01T10:30:00",
  "updated_at": "2025-11-01T10:30:00"
}
```

---

#### **GET** `/contacts/` - List Contacts

**Query Parameters:**

- `skip` (int, default: 0): Number of records to skip
- `limit` (int, default: 10): Maximum records to return

**Response (200):**

```json
[
  {
    "id": 1,
    "name": "John Doe",
    "phone": "+1-555-0123",
    "email": "john@example.com",
    "address": "123 Main St",
    "created_at": "2025-11-01T10:30:00",
    "updated_at": "2025-11-01T10:30:00"
  }
]
```

---

#### **GET** `/contacts/search/` - Search Contacts

**Query Parameters:**

- `query` (str, required): Search term
- `fuzzy` (bool, default: false): Enable fuzzy matching

**Response (200):**

```json
[
  {
    "contact": {
      "id": 1,
      "name": "John Doe",
      "phone": "+1-555-0123",
      "email": "john@example.com",
      "address": "123 Main St"
    },
    "score": 95.5
  }
]
```

---

#### **GET** `/contacts/{contact_id}` - Get Contact by ID

**Response (200):**

```json
{
  "id": 1,
  "name": "John Doe",
  "phone": "+1-555-0123",
  "email": "john@example.com",
  "address": "123 Main St",
  "created_at": "2025-11-01T10:30:00",
  "updated_at": "2025-11-01T10:30:00"
}
```

**Response (404):**

```json
{
  "detail": "Contact not found"
}
```

---

#### **PUT** `/contacts/{contact_id}` - Update Contact

**Request Body:** (all fields optional, at least one required)

```json
{
  "name": "Jane Doe",
  "email": "jane.doe@example.com"
}
```

**Response (200):**

```json
{
  "id": 1,
  "name": "Jane Doe",
  "phone": "+1-555-0123",
  "email": "jane.doe@example.com",
  "address": "123 Main St",
  "updated_at": "2025-11-01T11:00:00"
}
```

---

#### **DELETE** `/contacts/{contact_id}` - Delete Contact

**Response (204):** No content

**Response (404):**

```json
{
  "detail": "Contact not found"
}
```

---

## 💡 Usage Examples

### cURL Examples

**Create Contact:**

```bash
curl -X POST "http://127.0.0.1:8000/contacts/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "555-123-4567",
    "email": "john.doe@example.com",
    "address": "123 Main St"
  }'
```

**Search with Fuzzy Matching:**

```bash
curl "http://127.0.0.1:8000/contacts/search/?query=john&fuzzy=true"
```

**Update Contact:**

```bash
curl -X PUT "http://127.0.0.1:8000/contacts/1" \
  -H "Content-Type: application/json" \
  -d '{"phone": "555-999-8888"}'
```

**Delete Contact:**

```bash
curl -X DELETE "http://127.0.0.1:8000/contacts/1"
```

---

### Python Requests Example

```python
import requests

BASE_URL = "http://127.0.0.1:8000"

# Create contact
response = requests.post(
    f"{BASE_URL}/contacts/",
    json={
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "555-0123"
    }
)
contact = response.json()
print(f"Created: {contact['name']} (ID: {contact['id']})")

# Search with fuzzy matching
response = requests.get(
    f"{BASE_URL}/contacts/search/",
    params={"query": "jon", "fuzzy": True}
)
results = response.json()
for result in results:
    print(f"{result['contact']['name']} - Score: {result['score']}")

# Update contact
response = requests.put(
    f"{BASE_URL}/contacts/{contact['id']}",
    json={"phone": "555-9999"}
)
updated = response.json()
print(f"Updated: {updated['phone']}")
```

---

## 🎨 CLI Features

The Command-Line Interface provides a rich, interactive experience:

### Key Features

- **Menu-Driven Navigation** - Clear, numbered options for all operations
- **Beautiful Tables** - Rich-formatted tables for contact listings
- **Interactive Forms** - Step-by-step prompts for data entry
- **Smart Defaults** - Current values shown when updating
- **Safe Deletions** - Confirmation prompts for destructive actions
- **Fuzzy Search** - Toggle between standard and fuzzy search modes

### Example CLI Session

```
╭─────────────────────────────────────────╮
│   CONTACT MANAGEMENT SYSTEM             │
╰─────────────────────────────────────────╯

1. Add New Contact
2. View All Contacts
3. Search Contacts
4. Update Contact
5. Delete Contact
6. Exit

Enter your choice (1-6): 1

╭─────────────────────────────────────────╮
│   Add New Contact                       │
╰─────────────────────────────────────────╯

Enter name: John Doe
Enter phone: 555-0123
Enter email: john@example.com
Enter address: 123 Main St

✓ Contact created successfully (ID: 1)
```

---

## 🗄️ Database Schema

```sql
CREATE TABLE contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performance indexes
CREATE INDEX idx_contacts_name ON contacts(name);
CREATE INDEX idx_contacts_phone ON contacts(phone);
CREATE INDEX idx_contacts_email ON contacts(email);
```

---

## ⚙️ Configuration

All settings are centralized in `config/settings.py`:

```python
class Config:
    # Database
    DB_NAME = "contacts.db"
    
    # Pagination
    PAGE_SIZE = 10
    DEFAULT_SKIP = 0
    DEFAULT_LIMIT = 10
    
    # Validation
    MAX_NAME_LENGTH = 50
    MAX_PHONE_LENGTH = 20
    MAX_EMAIL_LENGTH = 100
    MAX_ADDRESS_LENGTH = 200
    PHONE_PATTERN = r'^[\d\s\-\+\(\)]+$'
    EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    # Fuzzy Search
    FUZZY_SEARCH_THRESHOLD = 60
    FUZZY_SEARCH_WEIGHTS = {
        'name': 10,
        'phone': 5,
        'email': 8,
        'address': 3
    }
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE = "contact_system.log"
```

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest -v

# Run with coverage report
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_api.py -v

# Run specific test
pytest tests/test_services.py::test_create_contact -v
```

### Test Coverage

- **Model Layer**: Validation rules, data structure
- **Database Layer**: CRUD operations, search queries
- **Service Layer**: Business logic, fuzzy search
- **API Layer**: Endpoints, error handling, pagination

---

## 🔐 Security Considerations

- **Input Validation**: All inputs validated via Pydantic models
- **SQL Injection**: Protected via parameterized queries
- **Email Validation**: Regex-based format checking
- **Phone Validation**: Pattern-based format verification
- **Error Handling**: Graceful error responses without exposing internals

### Production Recommendations

1. **Add Authentication**: Implement JWT or OAuth2
2. **Use HTTPS**: Deploy behind nginx with SSL
3. **Rate Limiting**: Prevent API abuse
4. **Environment Variables**: Store sensitive config externally
5. **Database Backups**: Schedule regular backups
6. **Monitoring**: Implement logging and alerting

---

## 🐞 Troubleshooting

|Issue|Solution|
|:--|:--|
|Port already in use|Change port: `uvicorn main:app --port 8001`|
|Database locked|Close other connections, check file permissions|
|Import errors|Ensure virtual environment is activated|
|Validation errors|Check input formats against patterns in config|
|Dependencies not found|Run `pip install -r requirements.txt`|
|Tests failing|Ensure test database is clean: delete `test_contacts.db`|

Check `contact_system.log` for detailed error messages.

---

## 🚀 Deployment

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t contact-management .
docker run -p 8000:8000 contact-management
```

---

## 🎯 Roadmap

- [ ] GraphQL API support
- [ ] Web UI (React/Vue frontend)
- [ ] Contact groups/tags
- [ ] Export/Import (CSV, JSON, vCard)
- [ ] PostgreSQL/MySQL support
- [ ] Contact photo attachments
- [ ] Email integration
- [ ] Calendar integration
- [ ] Bulk operations
- [ ] Advanced search filters

---

## 🤝 Contributing

Contributions welcome! Please follow these guidelines:

1. **Code Style**: Follow PEP 8, use type hints
2. **Testing**: Add tests for new features
3. **Documentation**: Update README and docstrings
4. **Architecture**: Maintain layer separation
5. **Commits**: Use clear, descriptive commit messages

---

## 📚 Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **Rich Library**: https://rich.readthedocs.io
- **Pydantic**: https://docs.pydantic.dev
- **Pytest**: https://docs.pytest.org

---

## 📄 License

This project is open source under the MIT License.

---

## 👤 Author

**Contact Management System v2.0**

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ using Python, FastAPI, and Rich**