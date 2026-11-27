"""Görev Takip Uygulaması - Flask Ana Uygulama"""
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from models import Task, TaskFilter
import database

app = Flask(__name__)
app.secret_key = 'gorev-takip-secret-key-2026'


@app.route('/')
def index():
    """Ana sayfa - Görevleri listeler ve istatistik gösterir"""
    tasks = database.get_tasks(filter_obj=TaskFilter(status='active'))
    stats = database.get_statistics()

    return render_template('index.html', tasks=tasks, stats=stats)


@app.route('/tasks')
def tasks_list():
    """Tüm görevleri listeler"""
    status = request.args.get('status', 'active')

    filter_obj = TaskFilter(status=status)
    tasks = database.get_tasks(filter_obj=filter_obj)

    return render_template('tasks.html', tasks=tasks, filter_status=status)


@app.route('/task/add', methods=['GET', 'POST'])
def add_task():
    """Yeni görev ekleme"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        due_date_str = request.form.get('due_date', '')
        priority = request.form.get('priority', 'medium')

        if not title:
            flash('Görev başlığı gereklidir!', 'danger')
            return render_template('add_task.html')

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Geçersiz tarih formatı!', 'danger')
                return render_template('add_task.html')

        task = Task(
            id=None,
            title=title,
            description=description if description else None,
            due_date=due_date,
            priority=priority
        )

        task_id = database.create_task(task)
        flash('Görev başarıyla eklendi! 🎉', 'success')
        return redirect(url_for('index'))

    return render_template('add_task.html')


@app.route('/task/<int:task_id>/toggle')
def toggle_status(task_id):
    """Görev durumunu değiştir - Tamamla/Ertelle"""
    task = database.get_task(task_id)
    if not task:
        flash('Görev bulunamadı!', 'danger')
        return redirect(url_for('index'))

    new_status = 'completed' if task.status != 'completed' else 'active'

    if database.update_task_status(task_id, new_status):
        if new_status == 'completed':
            flash(f'Tebrikler! "{task.title}" tamamlandı! 🎊', 'success')
        else:
            flash(f'"{task.title}" geri alındı.', 'info')
    else:
        flash('Durum güncellenemedi!', 'danger')

    return redirect(url_for('index'))


@app.route('/task/<int:task_id>/edit', methods=['GET', 'POST'])
def edit_task(task_id):
    """Görevi düzenle"""
    task = database.get_task(task_id)
    if not task:
        flash('Görev bulunamadı!', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        due_date_str = request.form.get('due_date', '')
        priority = request.form.get('priority', 'medium')

        if not title:
            flash('Görev başlığı gereklidir!', 'danger')
            return render_template('edit_task.html', task=task)

        due_date = None
        if due_date_str:
            try:
                due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Geçersiz tarih formatı!', 'danger')
                return render_template('edit_task.html', task=task)

        task.title = title
        task.description = description if description else None
        task.due_date = due_date
        task.priority = priority

        if database.update_task(task_id, task):
            flash('Görev güncellendi!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Güncelleme başarısız!', 'danger')

    return render_template('edit_task.html', task=task)


@app.route('/task/<int:task_id>/delete', methods=['POST'])
def delete_task(task_id):
    """Görevi sil"""
    task = database.get_task(task_id)
    if not task:
        flash('Görev bulunamadı!', 'danger')
        return redirect(url_for('index'))

    if database.delete_task(task_id):
        flash(f'"{task.title}" silindi.', 'success')
    else:
        flash('Silme başarısız!', 'danger')

    return redirect(url_for('index'))


@app.route('/completed')
def completed_tasks():
    """Tamamlanan görevleri göster"""
    tasks = database.get_tasks(filter_obj=TaskFilter(status='completed'))
    return render_template('tasks.html', tasks=tasks, filter_status='completed')


@app.errorhandler(404)
def not_found(error):
    flash('Sayfa bulunamadı!', 'danger')
    return redirect(url_for('index'))


if __name__ == '__main__':
    database.init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)