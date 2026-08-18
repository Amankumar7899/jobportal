import os
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import Company, JobPosting, Application, User
from schemas import company_schema, job_posting_schema, job_postings_schema, application_schema, applications_schema, application_status_update_schema
from decorators import employer_required
from marshmallow import ValidationError


employer_bp = Blueprint('employer', __name__, url_prefix='/api/employer')


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


# ============================================================
# Company Profile Endpoints
# ============================================================

@employer_bp.route('/company', methods=['POST'])
@employer_required
def create_company(current_user_id):
    """
    Create company profile for the authenticated employer.
    ---
    Request Body (JSON):
        name (str): Company name
        description (str, optional): Company description
        website (str, optional): Company website URL
    Returns:
        201: Company created
        400: Validation error
        409: Company profile already exists
    """
    # Check if company already exists
    existing = Company.query.filter_by(user_id=current_user_id).first()
    if existing:
        return jsonify({'error': 'Company profile already exists', 'company': company_schema.dump(existing)}), 409

    try:
        data = company_schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    company = Company(
        user_id=current_user_id,
        name=data['name'],
        description=data.get('description'),
        website=data.get('website')
    )

    db.session.add(company)
    db.session.commit()

    return jsonify({
        'message': 'Company profile created',
        'company': company_schema.dump(company)
    }), 201


@employer_bp.route('/company', methods=['GET'])
@employer_required
def get_company(current_user_id):
    """Get the authenticated employer's company profile."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    return jsonify(company_schema.dump(company)), 200


@employer_bp.route('/company', methods=['PUT', 'PATCH'])
@employer_required
def update_company(current_user_id):
    """Update the authenticated employer's company profile."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    try:
        data = company_schema.load(request.get_json() or {}, partial=True)
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    for key, value in data.items():
        setattr(company, key, value)

    db.session.commit()
    return jsonify({'message': 'Company profile updated', 'company': company_schema.dump(company)}), 200


# ============================================================
# Job Posting Endpoints
# ============================================================

@employer_bp.route('/jobs', methods=['POST'])
@employer_required
def create_job(current_user_id):
    """
    Create a new job posting.
    ---
    Request Body (JSON):
        title (str): Job title
        description (str): Job description
        status (str, optional): 'open' or 'closed' (default: 'open')
    Returns:
        201: Job created
        400: Validation error
        403: No company profile
    """
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile required', 'message': 'Create a company profile first'}), 403

    try:
        data = job_posting_schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    job = JobPosting(
        company_id=company.id,
        title=data['title'],
        description=data['description'],
        status=data.get('status', 'open')
    )

    db.session.add(job)
    db.session.commit()

    return jsonify({
        'message': 'Job posting created',
        'job': job_posting_schema.dump(job)
    }), 201


@employer_bp.route('/jobs', methods=['GET'])
@employer_required
def list_jobs(current_user_id):
    """List all job postings for the authenticated employer's company."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    jobs = JobPosting.query.filter_by(company_id=company.id).order_by(JobPosting.created_at.desc()).all()
    return jsonify(job_postings_schema.dump(jobs)), 200


@employer_bp.route('/jobs/<int:job_id>', methods=['GET'])
@employer_required
def get_job(current_user_id, job_id):
    """Get a specific job posting."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    job = JobPosting.query.filter_by(id=job_id, company_id=company.id).first()
    if not job:
        return jsonify({'error': 'Job not found'}), 404

    return jsonify(job_posting_schema.dump(job)), 200


@employer_bp.route('/jobs/<int:job_id>', methods=['PUT', 'PATCH'])
@employer_required
def update_job(current_user_id, job_id):
    """Update a job posting."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    job = JobPosting.query.filter_by(id=job_id, company_id=company.id).first()
    if not job:
        return jsonify({'error': 'Job not found'}), 404

    try:
        data = job_posting_schema.load(request.get_json() or {}, partial=True)
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    for key, value in data.items():
        setattr(job, key, value)

    db.session.commit()
    return jsonify({'message': 'Job updated', 'job': job_posting_schema.dump(job)}), 200


@employer_bp.route('/jobs/<int:job_id>', methods=['DELETE'])
@employer_required
def delete_job(current_user_id, job_id):
    """Delete a job posting."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    job = JobPosting.query.filter_by(id=job_id, company_id=company.id).first()
    if not job:
        return jsonify({'error': 'Job not found'}), 404

    db.session.delete(job)
    db.session.commit()
    return jsonify({'message': 'Job deleted'}), 200


# ============================================================
# Application Management Endpoints (Employer View)
# ============================================================

@employer_bp.route('/jobs/<int:job_id>/applications', methods=['GET'])
@employer_required
def list_applications_for_job(current_user_id, job_id):
    """
    List all applications for a specific job posting.
    Only accessible by the employer who owns the job.
    """
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    job = JobPosting.query.filter_by(id=job_id, company_id=company.id).first()
    if not job:
        return jsonify({'error': 'Job not found'}), 404

    applications = Application.query.filter_by(job_id=job_id).order_by(Application.applied_at.desc()).all()
    return jsonify(applications_schema.dump(applications)), 200


@employer_bp.route('/applications/<int:application_id>', methods=['GET'])
@employer_required
def get_application(current_user_id, application_id):
    """Get a specific application (employer view)."""
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    application = Application.query.join(JobPosting).filter(
        Application.id == application_id,
        JobPosting.company_id == company.id
    ).first()

    if not application:
        return jsonify({'error': 'Application not found'}), 404

    return jsonify(application_schema.dump(application)), 200


@employer_bp.route('/applications/<int:application_id>/status', methods=['PUT'])
@employer_required
def update_application_status(current_user_id, application_id):
    """
    Update an application's status.
    ---
    Request Body (JSON):
        status (str): One of 'Applied', 'Reviewed', 'Interviewing', 'Rejected'
    """
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    application = Application.query.join(JobPosting).filter(
        Application.id == application_id,
        JobPosting.company_id == company.id
    ).first()

    if not application:
        return jsonify({'error': 'Application not found'}), 404

    try:
        data = application_status_update_schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    application.status = data['status']
    db.session.commit()

    return jsonify({
        'message': 'Application status updated',
        'application': application_schema.dump(application)
    }), 200


@employer_bp.route('/applications/<int:application_id>/resume', methods=['GET'])
@employer_required
def download_resume(current_user_id, application_id):
    """
    Download an applicant's resume file.
    Securely serves the file from the uploads directory.
    """
    company = Company.query.filter_by(user_id=current_user_id).first()
    if not company:
        return jsonify({'error': 'Company profile not found'}), 404

    application = Application.query.join(JobPosting).filter(
        Application.id == application_id,
        JobPosting.company_id == company.id
    ).first()

    if not application:
        return jsonify({'error': 'Application not found'}), 404

    if not application.resume_file_path:
        return jsonify({'error': 'No resume file associated with this application'}), 404

    # Securely serve the file
    upload_folder = current_app.config['UPLOAD_FOLDER']
    try:
        return send_from_directory(
            upload_folder,
            os.path.basename(application.resume_file_path),
            as_attachment=True,
            download_name=f"{application.applicant.username}_resume{os.path.splitext(application.resume_file_path)[1]}"
        )
    except FileNotFoundError:
        return jsonify({'error': 'Resume file not found on server'}), 404