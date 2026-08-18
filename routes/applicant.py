import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import JobPosting, Application, Company
from schemas import job_postings_schema, application_schema, applications_schema
from decorators import applicant_required
from marshmallow import ValidationError


applicant_bp = Blueprint('applicant', __name__, url_prefix='/api/applicant')


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def save_resume_file(file) -> str:
    """
    Securely save uploaded resume file and return the relative file path.
    Uses UUID to prevent filename collisions.
    """
    if not file or file.filename == '':
        return None

    if not allowed_file(file.filename):
        return None

    # Secure the filename and add UUID to prevent collisions
    original_filename = secure_filename(file.filename)
    ext = os.path.splitext(original_filename)[1]
    unique_filename = f"{uuid.uuid4().hex}{ext}"

    # Ensure upload directory exists
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)

    # Return relative path for database storage
    return os.path.join('uploads', 'resumes', unique_filename)


# ============================================================
# Job Browsing Endpoints
# ============================================================

@applicant_bp.route('/jobs', methods=['GET'])
@applicant_required
def list_open_jobs(current_user_id):
    """
    List all open job postings.
    Supports optional query parameters for filtering.
    ---
    Query Parameters:
        search (str, optional): Search in title/description
        company_id (int, optional): Filter by company
    """
    query = JobPosting.query.filter_by(status='open').join(Company)

    # Optional search filter
    search = request.args.get('search', '').strip()
    if search:
        query = query.filter(
            db.or_(
                JobPosting.title.ilike(f'%{search}%'),
                JobPosting.description.ilike(f'%{search}%'),
                Company.name.ilike(f'%{search}%')
            )
        )

    # Optional company filter
    company_id = request.args.get('company_id', type=int)
    if company_id:
        query = query.filter(JobPosting.company_id == company_id)

    jobs = query.order_by(JobPosting.created_at.desc()).all()
    return jsonify(job_postings_schema.dump(jobs)), 200


@applicant_bp.route('/jobs/<int:job_id>', methods=['GET'])
@applicant_required
def get_job_details(current_user_id, job_id):
    """Get detailed information about a specific job posting."""
    job = JobPosting.query.filter_by(id=job_id, status='open').first()
    if not job:
        return jsonify({'error': 'Job not found or not open'}), 404

    return jsonify(job_postings_schema.dump([job])[0]), 200


# ============================================================
# Application Endpoints
# ============================================================

@applicant_bp.route('/jobs/<int:job_id>/apply', methods=['POST'])
@applicant_required
def apply_to_job(current_user_id, job_id):
    """
    Apply to a job posting with resume file upload.
    ---
    Request (multipart/form-data):
        resume (file): Resume file (.pdf or .docx), max 5MB
    Returns:
        201: Application submitted
        400: Validation error (missing file, wrong type, etc.)
        404: Job not found
        409: Already applied to this job
    """
    job = JobPosting.query.filter_by(id=job_id, status='open').first()
    if not job:
        return jsonify({'error': 'Job not found or not open for applications'}), 404

    # Check if already applied
    existing = Application.query.filter_by(job_id=job_id, user_id=current_user_id).first()
    if existing:
        return jsonify({'error': 'Already applied', 'message': 'You have already applied to this job'}), 409

    # Handle file upload
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file provided', 'message': 'Please upload a resume file (.pdf or .docx)'}), 400

    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected', 'message': 'Please select a resume file'}), 400

    if not allowed_file(file.filename):
        return jsonify({
            'error': 'Invalid file type',
            'message': 'Only .pdf and .docx files are allowed'
        }), 400

    # Save the resume file
    resume_path = save_resume_file(file)
    if not resume_path:
        return jsonify({'error': 'Failed to save resume', 'message': 'Could not process uploaded file'}), 500

    # Create application
    application = Application(
        job_id=job_id,
        user_id=current_user_id,
        resume_file_path=resume_path,
        status='Applied'
    )

    db.session.add(application)
    db.session.commit()

    return jsonify({
        'message': 'Application submitted successfully',
        'application': application_schema.dump(application)
    }), 201


@applicant_bp.route('/applications', methods=['GET'])
@applicant_required
def list_my_applications(current_user_id):
    """
    List all applications submitted by the authenticated applicant.
    """
    applications = Application.query.filter_by(user_id=current_user_id).order_by(Application.applied_at.desc()).all()
    return jsonify(applications_schema.dump(applications)), 200


@applicant_bp.route('/applications/<int:application_id>', methods=['GET'])
@applicant_required
def get_my_application(current_user_id, application_id):
    """Get details of a specific application."""
    application = Application.query.filter_by(id=application_id, user_id=current_user_id).first()
    if not application:
        return jsonify({'error': 'Application not found'}), 404

    return jsonify(application_schema.dump(application)), 200


@applicant_bp.route('/applications/<int:application_id>', methods=['DELETE'])
@applicant_required
def withdraw_application(current_user_id, application_id):
    """
    Withdraw an application (only if status is still 'Applied').
    """
    application = Application.query.filter_by(id=application_id, user_id=current_user_id).first()
    if not application:
        return jsonify({'error': 'Application not found'}), 404

    if application.status != 'Applied':
        return jsonify({
            'error': 'Cannot withdraw',
            'message': f'Application status is {application.status}, cannot withdraw'
        }), 400

    db.session.delete(application)
    db.session.commit()

    return jsonify({'message': 'Application withdrawn successfully'}), 200