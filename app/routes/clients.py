from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from app.models import Client, Subscription
from app import db
from datetime import datetime

clients_bp = Blueprint('clients', __name__, url_prefix='/clients')

@clients_bp.route('/')
@login_required
def list_clients():

    search = request.args.get('search', '')

    if search:

        clients = Client.query.filter(
            Client.full_name.ilike(f'%{search}%') |
            Client.phone.ilike(f'%{search}%')
        ).all()
    else:

        clients = Client.query.order_by(Client.reg_date.desc()).all()

    return render_template('clients/list.html', clients=clients, search=search)

@clients_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_client():
    if request.method == 'POST':
        name = request.form.get('full_name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        birth_str = request.form.get('birth_date')

        existing = Client.query.filter_by(phone=phone).first()
        if existing:
            flash('Клиент с таким телефоном уже существует!', 'warning')
            return redirect(url_for('clients.add_client'))

        birth = None
        if birth_str:
            birth = datetime.strptime(birth_str, '%Y-%m-%d').date()

        new_client = Client(full_name=name, phone=phone, email=email, birth_date=birth)
        db.session.add(new_client)
        db.session.commit()
        flash('Клиент успешно добавлен!', 'success')
        return redirect(url_for('clients.list_clients'))

    return render_template('clients/add.html')

@clients_bp.route('/<int:client_id>')
@login_required
def view_client(client_id):

    client = Client.query.get_or_404(client_id)

    subs = Subscription.query.filter_by(client_id=client_id).all()
    return render_template('clients/view.html', client=client, subs=subs)

@clients_bp.route('/<int:client_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_client(client_id):
    client = Client.query.get_or_404(client_id)

    if request.method == 'POST':
        client.full_name = request.form.get('full_name')
        client.phone = request.form.get('phone')
        client.email = request.form.get('email')
        birth_str = request.form.get('birth_date')
        if birth_str:
            client.birth_date = datetime.strptime(birth_str, '%Y-%m-%d').date()

        db.session.commit()
        flash('Данные клиента обновлены!', 'success')
        return redirect(url_for('clients.view_client', client_id=client.id))

    return render_template('clients/edit.html', client=client)

@clients_bp.route('/<int:client_id>/delete', methods=['POST'])
@login_required
def delete_client(client_id):
    client = Client.query.get_or_404(client_id)

    Subscription.query.filter_by(client_id=client_id).delete()
    db.session.delete(client)
    db.session.commit()
    flash('Клиент удалён', 'info')
    return redirect(url_for('clients.list_clients'))
