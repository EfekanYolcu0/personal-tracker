"""Veri tabanı işlemleri - SQL sorguları ve veri erişimi"""
import sqlite3
import os
from models import Task, TaskFilter
from datetime import datetime
from typing import List, Optional

DB_PATH = "gorev.db"


def get_db_connection():
    """Veri tabanı bağlantısı"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Veri tabanını oluştur"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            due_date DATE,
            status TEXT DEFAULT 'active',
            priority TEXT DEFAULT 'medium',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


def create_task(task: Task) -> int:
    """Yeni görev ekle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO tasks (title, description, due_date, status, priority)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        task.title,
        task.description,
        task.due_date.strftime('%Y-%m-%d') if task.due_date else None,
        task.status,
        task.priority
    ))

    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id


def get_tasks(filter_obj: TaskFilter = None) -> List[Task]:
    """Filtreli görevleri getir"""
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM tasks"
    params = []
    conditions = []

    if filter_obj:
        if filter_obj.status:
            conditions.append("status = ?")
            params.append(filter_obj.status)

        if filter_obj.priority:
            conditions.append("priority = ?")
            params.append(filter_obj.priority)

        if filter_obj.search:
            conditions.append("(title LIKE ? OR description LIKE ?)")
            search_pattern = f"%{filter_obj.search}%"
            params.extend([search_pattern, search_pattern])

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY created_at DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    tasks = []
    for row in rows:
        task = Task(
            id=row['id'],
            title=row['title'],
            description=row['description'],
            due_date=datetime.strptime(row['due_date'], '%Y-%m-%d').date() if row['due_date'] else None,
            status=row['status'],
            priority=row['priority'],
            created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S') if row['created_at'] else None,
            completed_at=datetime.strptime(row['completed_at'], '%Y-%m-%d %H:%M:%S') if row['completed_at'] else None
        )
        tasks.append(task)

    return tasks


def get_task(task_id: int) -> Optional[Task]:
    """Tek görev getir"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return Task(
            id=row['id'],
            title=row['title'],
            description=row['description'],
            due_date=datetime.strptime(row['due_date'], '%Y-%m-%d').date() if row['due_date'] else None,
            status=row['status'],
            priority=row['priority'],
            created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S') if row['created_at'] else None,
            completed_at=datetime.strptime(row['completed_at'], '%Y-%m-%d %H:%M:%S') if row['completed_at'] else None
        )
    return None


def update_task_status(task_id: int, status: str) -> bool:
    """Görev durumunu güncelle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    completed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S') if status == 'completed' else None

    cursor.execute('''
        UPDATE tasks
        SET status = ?, completed_at = ?
        WHERE id = ?
    ''', (status, completed_at, task_id))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def update_task(task_id: int, task: Task) -> bool:
    """Görevi güncelle"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE tasks
        SET title = ?, description = ?, due_date = ?, priority = ?
        WHERE id = ?
    ''', (
        task.title,
        task.description,
        task.due_date.strftime('%Y-%m-%d') if task.due_date else None,
        task.priority,
        task_id
    ))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def delete_task(task_id: int) -> bool:
    """Görevi sil"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def get_statistics() -> dict:
    """Görev istatistikleri"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) as cancelled
        FROM tasks
    ''')

    row = cursor.fetchone()

    stats = {
        'total': row['total'],
        'active': row['active'],
        'completed': row['completed'],
        'cancelled': row['cancelled'],
        'completion_rate': round((row['completed'] / row['total'] * 100) if row['total'] > 0 else 0, 1)
    }

    return stats