#!/usr/bin/env python
"""
Database initialization and seeding script for Job Portal.

This script:
1. Creates all database tables
2. Creates the uploads/resumes directory if it doesn't exist
3. Seeds the database with:
   - 1 Applicant user
   - 1 Employer user
   - 1 Company profile
   - 1 Open Job Posting

Run with: python init_db.py
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app import create_app
from extensions import db
from models import User, Company, JobPosting
from werkzeug.security import generate_password_hash


def create_upload_directory(app):
    """Create the uploads/resumes directory if it doesn't exist."""
    upload_folder = app.config['UPLOAD_FOLDER']
    Path(upload_folder).mkdir(parents=True, exist_ok=True)
    print(f"[OK] Upload directory ensured: {upload_folder}")


def seed_database(app):
    """Seed the database with initial data."""
    with app.app_context():
        # Check if data already exists
        if User.query.first():
            print("[WARN] Database already contains data. Skipping seed.")
            return

        print("[SEED] Seeding database...")

        # Create Applicant user
        applicant = User(
            username='john_applicant',
            email='john.applicant@example.com',
            role='applicant'
        )
        applicant.set_password('password123')
        db.session.add(applicant)
        print("  [OK] Created applicant: john_applicant")

        # Create Employer user
        employer = User(
            username='jane_employer',
            email='jane.employer@example.com',
            role='employer'
        )
        employer.set_password('password123')
        db.session.add(employer)
        print("  [OK] Created employer: jane_employer")

        db.session.flush()  # Get IDs without committing

        # Create Company profile for employer
        company = Company(
            user_id=employer.id,
            name='TechCorp Solutions',
            description='Leading technology solutions provider specializing in cloud infrastructure, AI/ML, and custom software development.',
            website='https://techcorp.example.com'
        )
        db.session.add(company)
        print("  [OK] Created company: TechCorp Solutions")

        db.session.flush()

        # Create Job Posting
        job = JobPosting(
            company_id=company.id,
            title='Senior Python Developer',
            description='We are looking for a Senior Python Developer to join our growing team. '
                        'You will be responsible for designing and implementing scalable backend services, '
                        'working with modern cloud technologies, and mentoring junior developers.\n\n'
                        'Requirements:\n'
                        '- 5+ years of Python experience\n'
                        '- Strong knowledge of Flask/FastAPI\n'
                        '- Experience with PostgreSQL and Redis\n'
                        '- Familiarity with AWS/GCP\n'
                        '- Understanding of CI/CD pipelines\n\n'
                        'Benefits:\n'
                        '- Competitive salary\n'
                        '- Remote work options\n'
                        '- Health insurance\n'
                        '- Professional development budget',
            status='open'
        )
        db.session.add(job)
        print("  [OK] Created job posting: Senior Python Developer")

        # Commit all changes
        db.session.commit()
        print("\n[SUCCESS] Database seeded successfully!")
        print("\n[CREDENTIALS] Test Credentials:")
        print("  Applicant: john.applicant@example.com / password123")
        print("  Employer:  jane.employer@example.com / password123")


def main():
    """Main entry point."""
    print("=" * 60)
    print("Job Portal - Database Initialization")
    print("=" * 60)

    # Create app
    app = create_app('development')

    # Create tables
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created")

    # Create upload directory
    create_upload_directory(app)

    # Seed database
    seed_database(app)

    print("\n" + "=" * 60)
    print("Initialization complete! You can now run the server:")
    print("  python app.py")
    print("=" * 60)


if __name__ == '__main__':
    main()