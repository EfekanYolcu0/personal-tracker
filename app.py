"""Kişisel Takip Uygulaması - Flask Ana Uygulama"""
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from models import Person, TrackRecord
import database

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'


@app.route('/')
def index():
    """Ana sayfa - tüm kişileri listeler"""
    persons = database.get_all_persons()
    pending = database.get_pending_reminders()

    return render_template('index.html', persons=persons, persons_count=len(persons), pending=pending)


@app.route('/persons')
def persons():
    """Kişi listesi sayfası"""
    persons = database.get_all_persons()
    return render_template('persons.html', persons=persons)


@app.route('/person/add', methods=['GET', 'POST'])
def add_person():
    """Yeni kişi ekleme"""
    if request.method == 'POST':
        name = request.form.get('name')
        nickname = request.form.get('nickname') or None
        category = request.form.get('category', 'bireysel')
        notes = request.form.get('notes') or None

        person = Person(id=None, name=name, nickname=nickname, category=category, notes=notes)
        person_id = database.create_person(person)

        flash('Kişi başarıyla eklendi!', 'success')
        return redirect(url_for('show_person', person_id=person_id))

    return render_template('add_person.html')


@app.route('/person/<int:person_id>')
def show_person(person_id):
    """Kişi detay sayfası"""
    person = database.get_person(person_id)
    if not person:
        flash('Kişi bulunamadı!', 'danger')
        return redirect(url_for('index'))

    records = database.get_track_records(person_id)
    return render_template('show_person.html', person=person, records=records)


@app.route('/person/<int:person_id>/edit', methods=['GET', 'POST'])
def edit_person(person_id):
    """Kişiyi düzenle"""
    person = database.get_person(person_id)
    if not person:
        flash('Kişi bulunamadı!', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name')
        nickname = request.form.get('nickname') or None
        category = request.form.get('category', 'bireysel')
        notes = request.form.get('notes') or None

        updated_person = Person(
            id=person_id,
            name=name,
            nickname=nickname,
            category=category,
            notes=notes,
            created_at=person.created_at
        )

        if database.update_person(person_id, updated_person):
            flash('Kişi güncellendi!', 'success')
            return redirect(url_for('show_person', person_id=person_id))
        else:
            flash('Güncelleme başarısız!', 'danger')

    return render_template('edit_person.html', person=person)


@app.route('/person/<int:person_id>/delete', methods=['POST'])
def delete_person(person_id):
    """Kişiyi sil"""
    person = database.get_person(person_id)
    if not person:
        flash('Kişi bulunamadı!', 'danger')
        return redirect(url_for('index'))

    if database.delete_person(person_id):
        flash(f'{person.name} başarıyla silindi!', 'success')
    else:
        flash('Silme başarısız!', 'danger')

    return redirect(url_for('index'))


@app.route('/person/<int:person_id>/record/add', methods=['GET', 'POST'])
def add_record(person_id):
    """Takip kaydı ekle"""
    person = database.get_person(person_id)
    if not person:
        flash('Kişi bulunamadı!', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        date_str = request.form.get('date')
        status = request.form.get('status')
        notes = request.form.get('notes') or None

        date = datetime.strptime(date_str, '%Y-%m-%d').date()

        record = TrackRecord(
            id=None,
            person_id=person_id,
            date=date,
            status=status,
            notes=notes
        )

        if database.create_track_record(record):
            flash('Takip kaydı eklendi!', 'success')
        else:
            flash('Bu tarih için zaten bir kayıt var!', 'warning')

        return redirect(url_for('show_person', person_id=person_id))

    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('add_record.html', person=person, today=today)


@app.errorhandler(404)
def not_found(error):
    flash('Sayfa bulunamadı!', 'danger')
    return redirect(url_for('index'))


if __name__ == '__main__':
    database.init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)