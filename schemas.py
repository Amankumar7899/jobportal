from marshmallow import fields, validate, validates, ValidationError
from flask_marshmallow import Marshmallow
from models import User, Company, JobPosting, Application
from extensions import ma


class UserSchema(ma.SQLAlchemyAutoSchema):
    """Schema for User model - excludes password hash."""
    class Meta:
        model = User
        load_instance = True
        exclude = ('password_hash',)
        dump_only = ('id', 'created_at')

    password = fields.String(required=True, load_only=True, validate=validate.Length(min=6))


class UserLoginSchema(ma.Schema):
    """Schema for user login."""
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class UserRegisterSchema(ma.Schema):
    """Schema for user registration."""
    username = fields.String(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6), load_only=True)
    role = fields.String(required=True, validate=validate.OneOf(['employer', 'applicant']))

    @validates('username')
    def validate_username(self, value):
        if User.query.filter_by(username=value).first():
            raise ValidationError('Username already exists')

    @validates('email')
    def validate_email(self, value):
        if User.query.filter_by(email=value).first():
            raise ValidationError('Email already registered')


class CompanySchema(ma.SQLAlchemyAutoSchema):
    """Schema for Company model."""
    class Meta:
        model = Company
        load_instance = True
        dump_only = ('id', 'user_id', 'created_at')


class JobPostingSchema(ma.SQLAlchemyAutoSchema):
    """Schema for JobPosting model."""
    class Meta:
        model = JobPosting
        load_instance = True
        dump_only = ('id', 'company_id', 'created_at')

    status = fields.String(validate=validate.OneOf(['open', 'closed']), missing='open')


class ApplicationSchema(ma.SQLAlchemyAutoSchema):
    """Schema for Application model."""
    class Meta:
        model = Application
        load_instance = True
        dump_only = ('id', 'user_id', 'applied_at')

    status = fields.String(
        validate=validate.OneOf(['Applied', 'Reviewed', 'Interviewing', 'Rejected']),
        missing='Applied'
    )


class ApplicationStatusUpdateSchema(ma.Schema):
    """Schema for updating application status (employer only)."""
    status = fields.String(
        required=True,
        validate=validate.OneOf(['Applied', 'Reviewed', 'Interviewing', 'Rejected'])
    )


# Instantiate schemas
user_schema = UserSchema()
user_login_schema = UserLoginSchema()
user_register_schema = UserRegisterSchema()
company_schema = CompanySchema()
job_posting_schema = JobPostingSchema()
job_postings_schema = JobPostingSchema(many=True)
application_schema = ApplicationSchema()
applications_schema = ApplicationSchema(many=True)
application_status_update_schema = ApplicationStatusUpdateSchema()