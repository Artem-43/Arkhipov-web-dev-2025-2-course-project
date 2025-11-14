from flask_migrate import Migrate
from flask import Flask, redirect, url_for, flash, request
from flask_login import LoginManager, current_user
import os

from app.models import db
from app.models import User
from . import users
from . import admin
from . import review

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile('config.py')

    db.init_app(app)
    
    with app.app_context():
        db.create_all()

    migrate = Migrate(app, db)

    login_manager = LoginManager(app)
    login_manager.login_view = 'users.login'
    login_manager.login_message = 'Для выполнения данного действия необходимо пройти процедуру аутентификации'
    login_manager.login_message_category = 'warning'


    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))
    
    app.register_blueprint(users.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(review.bp)
    app.route('/', endpoint='index')(users.index)
    
    return app