# Professional Job Portal Backend Engine

A production-ready Flask REST API for a job portal with role-based access control, file uploads, and comprehensive job application management.

## Features

- **Authentication & Authorization**: JWT-based auth with role-based access control (Employer / Applicant)
- **Company Profiles**: Employers can create and manage company profiles
- **Job Postings**: Full CRUD for job postings with open/closed status
- **Applications**: Applicants can apply with resume uploads (PDF/DOCX, max 5MB)
- **Application Management**: Employers can view applicants, update statuses, download resumes
- **File Storage**: Secure file upload with sanitized filenames, served via protected endpoints

---

## Quick Start (PowerShell)

### 1. Navigate to Project Directory
```powershell
cd C:\Users\amang\OneDrive\Desktop\Python_FullBackend\Project\jobportal
```

### 2. Create Virtual Environment
```powershell
python -m venv venv
```

### 3. Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 5. Initialize Database (Creates tables + seeds test data)
```powershell
python init_db.py
```

Expected output:
```
============================================================
Job Portal - Database Initialization
============================================================
✓ Database tables created
✓ Upload directory ensured: C:\...\jobportal\uploads\resumes
🌱 Seeding database...
  ✓ Created applicant: john_applicant
  ✓ Created employer: jane_employer
  ✓ Created company: TechCorp Solutions
  ✓ Created job posting: Senior Python Developer

✅ Database seeded successfully!

📋 Test Credentials:
  Applicant: john.applicant@example.com / password123
  Employer:  jane.employer@example.com / password123

============================================================
Initialization complete! You can now run the server:
  python app.py
============================================================
```

### 6. Run the Server
```powershell
python app.py
```

Server starts at: `http://localhost:5000`

---

## API Endpoints Summary

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user (employer/applicant) |
| POST | `/api/auth/login` | Login, returns JWT access token |
| GET | `/api/auth/me` | Get current user profile |

### Employer (Requires `employer` role)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/employer/company` | Create company profile |
| GET | `/api/employer/company` | Get company profile |
| PUT | `/api/employer/company` | Update company profile |
| POST | `/api/employer/jobs` | Create job posting |
| GET | `/api/employer/jobs` | List all job postings |
| GET | `/api/employer/jobs/<id>` | Get specific job |
| PUT | `/api/employer/jobs/<id>` | Update job posting |
| DELETE | `/api/employer/jobs/<id>` | Delete job posting |
| GET | `/api/employer/jobs/<id>/applications` | List applicants for a job |
| GET | `/api/employer/applications/<id>` | Get application details |
| PUT | `/api/employer/applications/<id>/status` | Update application status |
| GET | `/api/employer/applications/<id>/resume` | Download applicant resume |

### Applicant (Requires `applicant` role)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/applicant/jobs` | List open jobs (supports `?search=` & `?company_id=`) |
| GET | `/api/applicant/jobs/<id>` | Get job details |
| POST | `/api/applicant/jobs/<id>/apply` | Apply to job (multipart/form-data with resume file) |
| GET | `/api/applicant/applications` | List my applications |
| GET | `/api/applicant/applications/<id>` | Get application details |
| DELETE | `/api/applicant/applications/<id>` | Withdraw application (only if 'Applied') |

---

## Testing with Postman / Thunder Client

### 1. Register Users

**Register Employer:**
```
POST http://localhost:5000/api/auth/register
Content-Type: application/json

{
  "username": "my_employer",
  "email": "employer@test.com",
  "password": "password123",
  "role": "employer"
}
```

**Register Applicant:**
```
POST http://localhost:5000/api/auth/register
Content-Type: application/json

{
  "username": "my_applicant",
  "email": "applicant@test.com",
  "password": "password123",
  "role": "applicant"
}
```

### 2. Login & Get Tokens

**Login as Employer:**
```
POST http://localhost:5000/api/auth/login
Content-Type: application/json

{
  "email": "employer@test.com",
  "password": "password123"
}
```
> Copy the `access_token` from response. Use as `Authorization: Bearer <token>` in subsequent requests.

**Login as Applicant:** (same endpoint, different credentials)

---

### 3. Employer Flow: Create Company & Job

**Create Company Profile:**
```
POST http://localhost:5000/api/employer/company
Authorization: Bearer <employer_token>
Content-Type: application/json

{
  "name": "My Company",
  "description": "We build amazing things",
  "website": "https://mycompany.com"
}
```

**Create Job Posting:**
```
POST http://localhost:5000/api/employer/jobs
Authorization: Bearer <employer_token>
Content-Type: application/json

{
  "title": "Backend Developer",
  "description": "Build scalable APIs with Flask",
  "status": "open"
}
```

---

### 4. Applicant Flow: Browse & Apply with Resume Upload

**List Open Jobs:**
```
GET http://localhost:5000/api/applicant/jobs
Authorization: Bearer <applicant_token>
```

**Apply to Job (with File Upload):**

> **Important**: Use `multipart/form-data` (NOT JSON). In Postman: Body → form-data → KEY: `resume` (type: File) → SELECT your .pdf or .docx file.

```
POST http://localhost:5000/api/applicant/jobs/1/apply
Authorization: Bearer <applicant_token>
Content-Type: multipart/form-data

Form Data:
- resume: <your_resume.pdf> (File)
```

**View My Applications:**
```
GET http://localhost:5000/api/applicant/applications
Authorization: Bearer <applicant_token>
```

---

### 5. Employer Flow: Manage Applications

**View Applicants for a Job:**
```
GET http://localhost:5000/api/employer/jobs/1/applications
Authorization: Bearer <employer_token>
```

**Update Application Status:**
```
PUT http://localhost:5000/api/employer/applications/1/status
Authorization: Bearer <employer_token>
Content-Type: application/json

{
  "status": "Interviewing"
}
```
Valid statuses: `Applied`, `Reviewed`, `Interviewing`, `Rejected`

**Download Applicant Resume:**
```
GET http://localhost:5000/api/employer/applications/1/resume
Authorization: Bearer <employer_token>
```
> Returns the actual file for download. In Postman: Click "Send and Download" or use Thunder Client's download button.

---

## Test Data (from `init_db.py`)

| Role | Email | Password |
|------|-------|----------|
| Applicant | john.applicant@example.com | password123 |
| Employer | jane.employer@example.com | password123 |

Pre-seeded:
- Company: **TechCorp Solutions**
- Job: **Senior Python Developer** (ID: 1, Status: open)

---

## Project Structure

```
jobportal/
├── app.py                 # Application factory
├── config.py              # Configuration with defaults
├── extensions.py          # SQLAlchemy, Marshmallow, JWT init
├── models.py              # Database models (User, Company, JobPosting, Application)
├── schemas.py             # Marshmallow serialization schemas
├── decorators.py          # RBAC decorators (@employer_required, @applicant_required)
├── init_db.py             # Database initialization & seeding
├── requirements.txt       # Pinned dependencies
├── routes/
│   ├── __init__.py
│   ├── auth.py            # Auth endpoints
│   ├── employer.py        # Employer endpoints
│   └── applicant.py       # Applicant endpoints
├── uploads/
│   └── resumes/           # Uploaded resume files (auto-created)
└── jobportal.db           # SQLite database (auto-created)
```

---

## Configuration

Environment variables (optional, defaults in `config.py`):

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `dev-secret-key-change-in-production` | Flask secret key |
| `JWT_SECRET_KEY` | `jwt-secret-change-in-production` | JWT signing key |
| `DATABASE_URL` | `sqlite:///jobportal.db` | Database URI |
| `FLASK_ENV` | `development` | Environment (development/production/testing) |

---

## Security Notes

- Passwords hashed with bcrypt
- JWT tokens expire in 24 hours
- File uploads restricted to `.pdf` and `.docx` (5MB max)
- Filenames sanitized with `secure_filename` + UUID prefix
- Resume downloads protected by employer role verification
- SQL injection prevented via SQLAlchemy ORM

---

## Troubleshooting

### "Module not found" errors
Ensure virtual environment is activated and dependencies installed:
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Database locked / migration issues
Delete `jobportal.db` and re-run `python init_db.py`

### File upload fails
- Check file is `.pdf` or `.docx`
- Check file size < 5MB
- Ensure `uploads/resumes/` directory exists (auto-created on startup)

### CORS issues (for frontend integration)
Add `flask-cors` to requirements and configure in `app.py` if needed.

---

## License

MIT License - Feel free to use for learning or production.