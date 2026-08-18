from datetime import datetime
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    """User model supporting both employer and applicant roles."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'employer' or 'applicant'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    company = db.relationship('Company', back_populates='owner', uselist=False, cascade='all, delete-orphan')
    applications = db.relationship('Application', back_populates='applicant', cascade='all, delete-orphan')

    def set_password(self, password: str) -> None:
        """Hash and set password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify password against hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'


class Company(db.Model):
    """Company profile linked to an employer user."""
    __tablename__ = 'companies'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    owner = db.relationship('User', back_populates='company')
    job_postings = db.relationship('JobPosting', back_populates='company', cascade='all, delete-orphan')

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'description': self.description,
            'website': self.website,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<Company {self.name}>'


class JobPosting(db.Model):
    """Job posting created by a company."""
    __tablename__ = 'job_postings'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='open', nullable=False)  # 'open' or 'closed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    company = db.relationship('Company', back_populates='job_postings')
    applications = db.relationship('Application', back_populates='job', cascade='all, delete-orphan')

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.name if self.company else None,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<JobPosting {self.title} ({self.status})>'


class Application(db.Model):
    """Job application submitted by an applicant."""
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_postings.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    resume_file_path = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(20), default='Applied', nullable=False)  # Applied, Reviewed, Interviewing, Rejected
    applied_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    job = db.relationship('JobPosting', back_populates='applications')
    applicant = db.relationship('User', back_populates='applications')

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'job_id': self.job_id,
            'job_title': self.job.title if self.job else None,
            'company_name': self.job.company.name if self.job and self.job.company else None,
            'user_id': self.user_id,
            'applicant_username': self.applicant.username if self.applicant else None,
            'applicant_email': self.applicant.email if self.applicant else None,
            'resume_file_path': self.resume_file_path,
            'status': self.status,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None
        }

    def __repr__(self):
        return f'<Application {self.id} - Job:{self.job_id} User:{self.user_id} ({self.status})>'