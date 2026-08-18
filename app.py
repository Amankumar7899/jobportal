import os
from flask import Flask, jsonify
from config import config
from extensions import db, ma, jwt
from models import User, Company, JobPosting, Application


def create_app(config_name=None):
    """
    Application Factory function.
    Creates and configures the Flask application.
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    jwt.init_app(app)

    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token expired', 'message': 'Please log in again'}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token', 'message': 'Authentication required'}), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization required', 'message': 'Missing access token'}), 401

    # Register blueprints
    from routes.auth import auth_bp
    from routes.employer import employer_bp
    from routes.applicant import applicant_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(employer_bp)
    app.register_blueprint(applicant_bp)

    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'jobportal-api'}), 200

    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        return jsonify({
            'name': 'Professional Job Portal API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'employer': '/api/employer',
                'applicant': '/api/applicant'
            }
        }), 200

    # Global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found', 'message': 'The requested resource was not found'}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({'error': 'Method not allowed', 'message': 'The method is not allowed for this endpoint'}), 405

    @app.errorhandler(413)
    def file_too_large(error):
        return jsonify({'error': 'File too large', 'message': 'Maximum file size is 5MB'}), 413

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error', 'message': 'An unexpected error occurred'}), 500

    # Create tables if they don't exist (for development)
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)