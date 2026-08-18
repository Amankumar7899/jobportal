from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from flask_jwt_extended import JWTManager

# Initialize extensions without binding to app (Application Factory pattern)
db = SQLAlchemy()
ma = Marshmallow()
jwt = JWTManager()