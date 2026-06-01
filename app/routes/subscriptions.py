from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from app.models import Subscription, SubscriptionType, Client
from app import db
from datetime import date, timedelta, datetime

subscriptions_bp = Blueprint('subscriptions', __name__, url_prefix='/subscriptions')

@subscriptions_bp.route('/types')
@login_required
def list_types():
    types = SubscriptionType.query.all()
    return render_template('subscriptions/types.html', types=types)

@subscriptions_bp.route('/types/add', methods=['GET', 'POST'])
@login_required
def add_type():
    if request.method == 'POST':
        visits = request.form.get('visits_limit')
        new_type = SubscriptionType(
            name=request.form.get('name'),
            duration_days=int(request.form.get('duration_days')),
            visits_limit=int(visits) if visits else None,
            price=request.form.get('price'),
            description=request.form.get('description')
        )
        db.session.add(new_type)
        db.session.commit()
        flash('Вид абонемента добавлен!', 'success')
        return redirect(url_for('subscriptions.list_types'))
    return render_template('subscriptions/add_type.html')

@subscriptions_bp.route('/types/<int:type_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_type(type_id):
    t = SubscriptionType.query.get_or_404(type_id)
    if request.method == 'POST':
        visits = request.form.get('visits_limit')
        t.name = request.form.get('name')
        t.duration_days = int(request.form.get('duration_days'))
        t.visits_limit = int(visits) if visits else None
        t.price = request.form.get('price')
        t.description = request.form.get('description')
        db.session.commit()
        flash('Вид абонемента обновлён!', 'success')
        return redirect(url_for('subscriptions.list_types'))
    return render_template('subscriptions/edit_type.html', t=t)

@subscriptions_bp.route('/types/<int:type_id>/delete', methods=['POST'])
@login_required
def delete_type(type_id):
    t = SubscriptionType.query.get_or_404(type_id)
    if t.subscriptions:
        flash('Нельзя удалить: есть выданные абонементы этого вида', 'warning')
        return redirect(url_for('subscriptions.list_types'))
    db.session.delete(t)
    db.session.commit()
    flash('Вид абонемента удалён', 'info')
    return redirect(url_for('subscriptions.list_types'))

@subscriptions_bp.route('/')
@login_required
def list_subscriptions():
    today = date.today()
    subs = Subscription.query.join(Client).join(SubscriptionType).order_by(
        Subscription.end_date.asc()
    ).all()
    return render_template('subscriptions/list.html', subs=subs, today=today)

@subscriptions_bp.route('/assign', methods=['GET', 'POST'])
@login_required
def assign_subscription():
    if request.method == 'POST':
        type_id = int(request.form.get('type_id'))
        start = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
        sub_type = SubscriptionType.query.get(type_id)
        new_sub = Subscription(
            client_id=int(request.form.get('client_id')),
            type_id=type_id,
            start_date=start,
            end_date=start + timedelta(days=sub_type.duration_days),
            status='active'
        )
        db.session.add(new_sub)
        db.session.commit()
        flash('Абонемент выдан клиенту!', 'success')
        return redirect(url_for('subscriptions.list_subscriptions'))
    clients = Client.query.order_by(Client.full_name).all()
    types = SubscriptionType.query.all()
    return render_template('subscriptions/assign.html',
                           clients=clients, types=types,
                           today=date.today().isoformat())

@subscriptions_bp.route('/<int:sub_id>/freeze', methods=['POST'])
@login_required
def freeze_subscription(sub_id):
    sub = Subscription.query.get_or_404(sub_id)
    if sub.status == 'active':
        sub.status = 'frozen'
        flash('Абонемент заморожен', 'info')
    elif sub.status == 'frozen':
        sub.status = 'active'
        flash('Абонемент разморожен', 'success')
    db.session.commit()
    return redirect(url_for('subscriptions.list_subscriptions'))

@subscriptions_bp.route('/<int:sub_id>/delete', methods=['POST'])
@login_required
def delete_subscription(sub_id):
    sub = Subscription.query.get_or_404(sub_id)
    db.session.delete(sub)
    db.session.commit()
    flash('Абонемент удалён', 'info')
    return redirect(url_for('subscriptions.list_subscriptions'))
