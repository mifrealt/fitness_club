from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash, generate_password_hash
from app.models import User
from app import db

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        user_login = request.form.get('login')
        user_password = request.form.get('password')

        user = User.query.filter_by(login=user_login).first()

        if user and check_password_hash(user.password, user_password):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Неверный логин или пароль', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required 
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/setup', methods=['GET', 'POST'])
def setup():

    if User.query.count() > 0:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        new_login = request.form.get('login')
        new_password = request.form.get('password')
        new_name = request.form.get('full_name')

        hashed = generate_password_hash(new_password)
        admin = User(login=new_login, password=hashed, full_name=new_name, role='admin')
        db.session.add(admin)
        db.session.commit()
        flash('Администратор создан! Войдите в систему.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/setup.html')
