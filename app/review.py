from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, current_app
from flask_login import login_user, logout_user, current_user, login_required
from flask_login import login_user
from passlib.hash import scrypt
import bleach
import os
from werkzeug.utils import secure_filename
from app.models import db, Book, Review, User

bp = Blueprint('review', __name__, url_prefix='/review')


@bp.route('/<int:book_id>')
def book(book_id):
    book = db.session.query(Book).get(book_id)
    if not book:
        abort(404, description="Книга не найдена")

    reviews = db.session.query(Review).filter_by(book_id=book_id).all()

    return render_template('book.html', book=book, reviews=reviews, user=current_user)


@bp.route('/create/<int:book_id>', methods=['GET', 'POST'])
@login_required
def create_review(book_id):
    book = db.session.query(Book).get(book_id)
    if not book:
        flash("Книга не найдена", "warning")
        return redirect(url_for('users.index'))

    if request.method == 'POST':
        rating = request.form.get('rating')
        text = request.form.get('text')

        if not rating or not text:
            flash("Пожалуйста, заполните все поля", "danger")
            return render_template('review_form.html', book=book)

        try:
            rating = int(rating)
            if rating < 1 or rating > 10:
                raise ValueError
        except ValueError:
            flash("Оценка должна быть числом от 1 до 10", "danger")
            return render_template('review_form.html', book=book)

        review = Review(
            book_id=book.id,
            user_id=current_user.id,
            rating=rating,
            text=text
        )
        db.session.add(review)
        db.session.commit()

        flash("Рецензия успешно добавлена!", "success")
        return redirect(url_for('review.book', book_id=book.id))

    return render_template('review_form.html', book=book)


@bp.route('/delete_review/<int:review_id>')
@login_required
def delete_review(review_id):
    review = db.session.query(Review).get_or_404(review_id)
    
    if review.user_id != current_user.id and current_user.role.name != 'admin':
        flash('У вас нет прав для удаления этой рецензии', 'error')
        return redirect(url_for('users.profile'))

    book_title = review.book.title
    is_own_review = review.user_id == current_user.id
    
    db.session.delete(review)
    db.session.commit()
    
    if is_own_review:
        flash(f'Ваша рецензия на книгу "{book_title}" удалена', 'success')
    else:
        flash(f'Рецензия пользователя {review.user.username} на книгу "{book_title}" удалена', 'success')
    
    next_page = request.referrer or url_for('users.profile')
    return redirect(next_page)



@bp.route('/edit_review/<int:review_id>', methods=['GET', 'POST'])
@login_required
def edit_review(review_id):
    review = db.session.query(Review).get_or_404(review_id)
    
    # Проверяем права доступа: пользователь может редактировать только свои рецензии,
    # админ может редактировать любые
    if review.user_id != current_user.id and current_user.role.name != 'admin':
        flash('У вас нет прав для редактирования этой рецензии', 'error')
        return redirect(url_for('users.profile'))
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            rating = request.form.get('rating', type=int)
            text = request.form.get('text', '').strip()
            
            # Валидация данных
            if not rating or rating < 1 or rating > 10:
                flash('Оценка должна быть от 1 до 10', 'error')
                return render_template('edit_review.html', review=review)
            
            if not text:
                flash('Текст рецензии не может быть пустым', 'error')
                return render_template('edit_review.html', review=review)
            
            # Обновляем рецензию
            review.rating = rating
            review.text = text
            db.session.commit()
            
            # Сообщение об успехе
            if review.user_id == current_user.id:
                flash('Рецензия успешно обновлена', 'success')
            else:
                flash(f'Рецензия пользователя {review.user.username} обновлена', 'success')
            
            return redirect(url_for('users.profile'))
            
        except Exception as e:
            db.session.rollback()
            flash('Произошла ошибка при обновлении рецензии', 'error')
            print(f"Error updating review: {e}")
    
    # GET запрос - показываем форму редактирования
    return render_template('edit_review.html', review=review)