"""Veri tabanı işlemleri"""
import sqlite3
import os
from models import Person, TrackRecord
from datetime import datetime
from typing import List, Optional

DB_PATH = "tracker.db"


def get_db_connection():
    """Veri tabanı bağlantısı oluştur"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Veri tabanını oluştur ve tabloları ekle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            nickname TEXT,
            category TEXT DEFAULT 'bireysel',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS track_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER NOT NULL,
            date DATE NOT NULL,
            status TEXT NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (person_id) REFERENCES persons (id) ON DELETE CASCADE,
            UNIQUE(person_id, date)
        )
    ''')

    conn.commit()
    conn.close()


def create_person(person: Person) -> int:
    """Yeni kişi ekle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO persons (name, nickname, category, notes)
        VALUES (?, ?, ?, ?)
    ''', (person.name, person.nickname, person.category, person.notes))

    person_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return person_id


def get_all_persons() -> List[Person]:
    """Tüm kişileri getir"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM persons ORDER BY name')
    rows = cursor.fetchall()
    conn.close()

    return [Person(**dict(row)) for row in rows]


def get_person(person_id: int) -> Optional[Person]:
    """Belirli bir kişiyi getir"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM persons WHERE id = ?', (person_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return Person(**dict(row))
    return None


def update_person(person_id: int, person: Person) -> bool:
    """Kişiyi güncelle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE persons
        SET name = ?, nickname = ?, category = ?, notes = ?
        WHERE id = ?
    ''', (person.name, person.nickname, person.category, person.notes, person_id))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def delete_person(person_id: int) -> bool:
    """Kişiyi sil"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('DELETE FROM persons WHERE id = ?', (person_id,))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def create_track_record(record: TrackRecord) -> bool:
    """Takip kaydı ekle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute('''
            INSERT INTO track_records (person_id, date, status, notes)
            VALUES (?, ?, ?, ?)
        ''', (record.person_id, record.date.strftime('%Y-%m-%d'), record.status, record.notes))

        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Aynı tarih için kayıt var
        return False
    finally:
        conn.close()


def get_track_records(person_id: int, limit: int = 30) -> List[TrackRecord]:
    """Kişinin takip kayıtlarını getir"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM track_records
        WHERE person_id = ?
        ORDER BY date DESC
        LIMIT ?
    ''', (person_id, limit))

    rows = cursor.fetchall()
    conn.close()

    records = []
    for row in rows:
        record = TrackRecord(**dict(row))
        record.date = datetime.strptime(row['date'], '%Y-%m-%d').date()
        records.append(record)

    return records


def get_pending_reminders() -> List[tuple]:
    """Hatırlatma için bekleyen kayıtları getir (yeni günlük kaydı olmayanlar)"""
    conn = get_db_connection()
    cursor = conn.cursor()

    today = datetime.now().strftime('%Y-%m-%d')

    cursor.execute('''
        SELECT DISTINCT t.person_id, p.name, p.nickname
        FROM track_records t
        LEFT JOIN track_records t2 ON t.person_id = t2.person_id
            AND t2.date = ? AND t2.created_at > t.created_at
        JOIN persons p ON t.person_id = p.id
        WHERE t2.person_id IS NULL
    ''', (today,))

    reminders = cursor.fetchall()
    conn.close()

    return reminders