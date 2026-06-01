from flask import Blueprint, render_template
from flask_login import login_required
from app.models import Client, Subscription, Schedule, Trainer
from datetime import date, datetime

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():

    total_clients = Client.query.count()

    today = date.today()
    active_subs = Subscription.query.filter(
        Subscription.status == 'active',
        Subscription.end_date >= today
    ).count()

    total_lessons = Schedule.query.count()

    total_trainers = Trainer.query.count()

    recent_clients = Client.query.order_by(Client.reg_date.desc()).limit(5).all()

    from datetime import timedelta
    soon_date = today + timedelta(days=7)
    expiring_soon = Subscription.query.filter(
        Subscription.status == 'active',
        Subscription.end_date >= today,
        Subscription.end_date <= soon_date
    ).all()

    return render_template(
        'main/dashboard.html',
        total_clients=total_clients,
        active_subs=active_subs,
        total_lessons=total_lessons,
        total_trainers=total_trainers,
        recent_clients=recent_clients,
        expiring_soon=expiring_soon,
        now=datetime.now()
    )
