from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app
from flask_login import login_user, logout_user, current_user, login_required
from flask_login import login_user
from passlib.hash import scrypt
import bleach
import os
from werkzeug.utils import secure_filename
from app.models import db, Book

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
UPLOAD_FOLDER = 'app/static/uploads'


bp = Blueprint('admin', __name__, url_prefix='/admin')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.role.name != 'admin':
        flash("У вас нет прав для добавления книги", "danger")
        return redirect(url_for('users.index'))

    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        description = request.form.get('description')
        file = request.files.get('cover')

        cover_path = None
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static/uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            cover_path = f'/static/uploads/{filename}'

        new_book = Book(
            title=title,
            author=author,
            description=description,
            cover_url=cover_path
        )

        db.session.add(new_book)
        db.session.commit()

        flash("Книга успешно добавлена!", "success")
        return redirect(url_for('users.index'))

    return render_template('create_book.html')



@bp.route('/delete/<int:book_id>', methods=['POST'])
@login_required
def delete(book_id):
    if current_user.role.name != 'admin':
        flash("У вас нет прав для удаления книги", "danger")
        return redirect(url_for('users.index'))

    book = db.session.query(Book).get(book_id)
    if not book:
        flash("Книга не найдена", "warning")
        return redirect(url_for('users.index'))
    if book.cover_url:
        cover_path = os.path.join('app', book.cover_url.lstrip('/'))  # путь к файлу
        if os.path.exists(cover_path):
            os.remove(cover_path)

    db.session.delete(book)
    db.session.commit()

    flash("Книга успешно удалена", "success")
    return redirect(url_for('users.index'))