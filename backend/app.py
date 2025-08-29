import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv
from celery import Celery, Task
from flask_caching import Cache
from flask_mail import Mail

load_dotenv()

def create_celery(app):
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.import_name, broker=app.config['CELERY_BROKER_URL'])
    celery_app.Task = FlaskTask
    celery_app.set_default()
    app.extensions["celery"] = celery_app
    return celery_app

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cache = Cache()
mail = Mail()

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../v1.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['CELERY_BROKER_URL'] = 'redis://127.0.0.1:6379/0'
app.config['CELERY_RESULT_BACKEND'] = 'redis://127.0.0.1:6379/0'

app.config['CACHE_TYPE'] = 'RedisCache'
app.config['CACHE_REDIS_URL'] = 'redis://127.0.0.1:6379/1'
app.config['CACHE_DEFAULT_TIMEOUT'] = 300

app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
mail_use_tls_str = os.environ.get('MAIL_USE_TLS', 'false').lower()
app.config['MAIL_USE_TLS'] = mail_use_tls_str in ['true', '1', 't']
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER')


db.init_app(app)
migrate.init_app(app, db)
jwt.init_app(app)
cache.init_app(app)
mail.init_app(app)
CORS(app)

celery = create_celery(app)

from .models import user, parking
from .routes.auth import auth_bp
from .routes.admin import admin_bp
from .routes.user import user_bp
from . import tasks

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(user_bp, url_prefix='/api/user')

@app.cli.command("create-admin")
def create_admin():
    """Creates the admin user with default credentials."""
    if user.User.query.filter_by(role='admin').first():
        print('Admin user already exists.')
        return
    
    admin = user.User(
        username='admin', 
        email='admin@parkingapp.com', 
        role='admin'
    )
    admin.set_password('admin123')
    
    db.session.add(admin)
    db.session.commit()
    print('Admin user created successfully.')
    print('Username: admin')
    print('Password: admin123')