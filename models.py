"""Veri modelleri - Kişi ve takip kayıtları"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Person:
    """Kişi/kontaç veri modeli"""
    id: Optional[int]
    name: str
    nickname: Optional[str] = None
    category: str = "bireysel"  # bireysel, profesyonel, sosyal, vb.
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class TrackRecord:
    """Takip kaydı modeli"""
    id: Optional[int]
    person_id: int
    date: datetime
    status: str  # 'var', 'yok', 'bekliyor' gibi
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()