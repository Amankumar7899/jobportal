from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, get_jwt_identity
from extensions import db
from models import User
from schemas import user_register_schema, user_login_schema, user_schema
from marshmallow import ValidationError


auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user (employer or applicant).
    ---
    Request Body:
        username (str): Unique username
        email (str): Unique email
        password (str): Minimum 6 characters
        role (str): 'employer' or 'applicant'
    Returns:
        201: User created with access token
        400: Validation error
        409: Username or email already exists
    """
    try:
        data = user_register_schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    # Create new user
    user = User(
        username=data['username'],
        email=data['email'],
        role=data['role']
    )
    user.set_password(data['password'])

    try:
        db.session.add(user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f'Registration error: {e}')
        return jsonify({'error': 'Registration failed', 'message': 'Database error'}), 500

    # Generate JWT with role claim
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={'role': user.role}
    )

    return jsonify({
        'message': 'Registration successful',
        'user': user_schema.dump(user),
        'access_token': access_token
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and return JWT access token.
    ---
    Request Body:
        email (str): User email
        password (str): User password
    Returns:
        200: Access token with user info
        401: Invalid credentials
        400: Validation error
    """
    try:
        data = user_login_schema.load(request.get_json() or {})
    except ValidationError as err:
        return jsonify({'error': 'Validation failed', 'messages': err.messages}), 400

    user = User.query.filter_by(email=data['email']).first()

    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials', 'message': 'Incorrect email or password'}), 401

    # Generate JWT with role claim
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={'role': user.role}
    )

    return jsonify({
        'message': 'Login successful',
        'user': user_schema.dump(user),
        'access_token': access_token
    }), 200


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """
    Get current authenticated user's profile.
    Requires valid JWT in Authorization header.
    """
    from flask_jwt_extended import verify_jwt_in_request
    verify_jwt_in_request()
    user_id = get_jwt_identity()
    user = User.query.get_or_404(user_id)
    return jsonify(user_schema.dump(user)), 200