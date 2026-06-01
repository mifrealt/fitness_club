from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_required
from app.models import Schedule, Trainer, Hall
from app import db
import os, uuid

schedule_bp = Blueprint('schedule', __name__, url_prefix='/schedule')

DAYS = {0: 'Понедельник', 1: 'Вторник', 2: 'Среда',
        3: 'Четверг', 4: 'Пятница', 5: 'Суббота', 6: 'Воскресенье'}

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@schedule_bp.route('/')
@login_required
def view_schedule():
    lessons = Schedule.query.order_by(Schedule.day_of_week, Schedule.start_time).all()
    schedule_by_day = {}
    for day_num, day_name in DAYS.items():
        schedule_by_day[day_name] = [l for l in lessons if l.day_of_week == day_num]
    return render_template('schedule/view.html', schedule_by_day=schedule_by_day)

@schedule_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_lesson():
    if request.method == 'POST':
        lesson = Schedule(
            lesson_name=request.form.get('lesson_name'),
            day_of_week=int(request.form.get('day_of_week')),
            start_time=request.form.get('start_time'),
            end_time=request.form.get('end_time'),
            trainer_id=request.form.get('trainer_id') or None,
            hall_id=request.form.get('hall_id') or None,
            max_clients=int(request.form.get('max_clients', 20))
        )
        db.session.add(lesson)
        db.session.commit()
        flash('Занятие добавлено!', 'success')
        return redirect(url_for('schedule.view_schedule'))
    return render_template('schedule/add.html',
                           trainers=Trainer.query.all(),
                           halls=Hall.query.all(),
                           days=DAYS)

@schedule_bp.route('/<int:lesson_id>/delete', methods=['POST'])
@login_required
def delete_lesson(lesson_id):
    lesson = Schedule.query.get_or_404(lesson_id)
    db.session.delete(lesson)
    db.session.commit()
    flash('Занятие удалено', 'info')
    return redirect(url_for('schedule.view_schedule'))

@schedule_bp.route('/trainers')
@login_required
def list_trainers():
    trainers = Trainer.query.all()
    return render_template('schedule/trainers.html', trainers=trainers)

@schedule_bp.route('/trainers/add', methods=['GET', 'POST'])
@login_required
def add_trainer():
    if request.method == 'POST':
        photo_filename = None
        file = request.files.get('photo')

        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            photo_filename = f"trainer_{uuid.uuid4().hex}.{ext}"
            upload_path = os.path.join(current_app.root_path, 'static', 'trainers')
            os.makedirs(upload_path, exist_ok=True)
            file.save(os.path.join(upload_path, photo_filename))

        t = Trainer(
            full_name=request.form.get('full_name'),
            specialty=request.form.get('specialty'),
            phone=request.form.get('phone'),
            photo=photo_filename
        )
        db.session.add(t)
        db.session.commit()
        flash('Тренер добавлен!', 'success')
        return redirect(url_for('schedule.list_trainers'))
    return render_template('schedule/add_trainer.html')

@schedule_bp.route('/trainers/<int:trainer_id>/delete', methods=['POST'])
@login_required
def delete_trainer(trainer_id):
    t = Trainer.query.get_or_404(trainer_id)

    if t.photo:
        photo_path = os.path.join(current_app.root_path, 'static', 'trainers', t.photo)
        if os.path.exists(photo_path):
            os.remove(photo_path)
    db.session.delete(t)
    db.session.commit()
    flash('Тренер удалён', 'info')
    return redirect(url_for('schedule.list_trainers'))

@schedule_bp.route('/halls')
@login_required
def list_halls():
    return render_template('schedule/halls.html', halls=Hall.query.all())

@schedule_bp.route('/halls/add', methods=['GET', 'POST'])
@login_required
def add_hall():
    if request.method == 'POST':
        h = Hall(name=request.form.get('name'), capacity=request.form.get('capacity'))
        db.session.add(h)
        db.session.commit()
        flash('Зал добавлен!', 'success')
        return redirect(url_for('schedule.list_halls'))
    return render_template('schedule/add_hall.html')

@schedule_bp.route('/halls/<int:hall_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_hall(hall_id):
    h = Hall.query.get_or_404(hall_id)
    if request.method == 'POST':
        h.name = request.form.get('name')
        h.capacity = request.form.get('capacity') or None
        db.session.commit()
        flash('Зал обновлён!', 'success')
        return redirect(url_for('schedule.list_halls'))
    return render_template('schedule/edit_hall.html', hall=h)

@schedule_bp.route('/halls/<int:hall_id>/delete', methods=['POST'])
@login_required
def delete_hall(hall_id):
    h = Hall.query.get_or_404(hall_id)
    db.session.delete(h)
    db.session.commit()
    flash('Зал удалён', 'info')
    return redirect(url_for('schedule.list_halls'))
