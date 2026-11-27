"""Görev modeli - Veri yapıları"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    """Görev veri modeli - Veri yapısı örneği"""
    id: Optional[int]
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    status: str = "active"
    priority: str = "medium"
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


@dataclass
class TaskFilter:
    """Görev filtreleri - Veri yapısı örneği"""
    status: Optional[str] = None
    priority: Optional[str] = None
    search: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None