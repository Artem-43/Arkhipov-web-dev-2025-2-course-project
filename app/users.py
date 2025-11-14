from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User, Book, Review

bp = Blueprint('users', __name__, url_prefix='/')

@bp.route('/')
def index():
    books = db.session.query(Book).all()
    return render_template('index.html', books=books, user=current_user)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = db.session.query(User).filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('users.index'))
        else:
            flash("Невозможно аутентифицироваться с указанными логином и паролем", "danger")
            return render_template('login.html')
        
    return render_template('login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('users.index'))

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if db.session.query(User).filter_by(email=email).first():
            flash('Пользователь с таким email уже существует', 'warning')
            return redirect(url_for('users.register'))

        new_user = User(
            username=username,
            email=email,
            role_id=1
        )
        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash('Регистрация успешна. Войдите в систему', 'success')
        return redirect(url_for('users.login'))

    return render_template('register.html')


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('users.login'))


@bp.route('/profile')
@login_required
def profile():
    user_reviews = db.session.query(Review).filter_by(user_id=current_user.id).all()

    book_ids = {review.book_id for review in user_reviews}
    books = db.session.query(Book).filter(Book.id.in_(book_ids)).all()

    all_reviews = None
    if current_user.role.name == 'admin':
        all_reviews = db.session.query(Review).all()

    return render_template('profile.html', user=current_user, reviews=user_reviews, books=books, all_reviews=all_reviews)