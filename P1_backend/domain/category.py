import uuid
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Type
from shared.domain_event import DomainEvent
from domain.category_events import (
    CategoryCreated,
    CategoryUpdated,
    CategoryActivated,
    CategoryDeactivated,
)

MAX_NAME = 255

@dataclass
class Category:
    name: str
    description: str = ""
    is_active: bool = True
    id: Optional[str] = field(default=None)

    # lista interna de domain events
    _domain_events: List[DomainEvent] = field(default_factory=list, init=False, repr=False)

    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())

        self.name = self._validate_name(self.name)
        self.description = self.description or ""
        self.is_active = bool(self.is_active)

        # registra evento de criação com todos os dados
        self._record_event(
            CategoryCreated(
                category_id=self.id,
                name=self.name,
                description=self.description,
                is_active=self.is_active,
            )
        )

    def _record_event(self, event: DomainEvent) -> None:
        self._domain_events.append(event)

    def clear_domain_events(self) -> List[DomainEvent]:
        events_copy = self._domain_events[:]
        self._domain_events.clear()
        return events_copy

    def to_dict(self) -> Dict[str, any]:
        return {
            "class_name": self.__class__.__name__,
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            description=data.get("description"),
            is_active=data.get("is_active")
    )

    @staticmethod
    def _validate_name(name: str) -> str:
        if not isinstance(name, str):
            raise TypeError("name deve ser string")
        n = name.strip()
        if not n:
            raise ValueError("name é obrigatório")
        if len(n) > MAX_NAME:
            raise ValueError(f"name deve ter no máximo {MAX_NAME} caracteres")
        return n

    def update(self, *, name: Optional[str] = None, description: Optional[str] = None) -> None:
        old_name = self.name
        old_description = self.description
        old_is_active = self.is_active
        updated = False

        if name is not None and name != self.name:
            self.name = self._validate_name(name)
            updated = True

        if description is not None and description != self.description:
            self.description = description
            updated = True

        if updated:
            self._record_event(
                CategoryUpdated(
                    category_id=self.id,
                    old_name=old_name,
                    new_name=self.name,
                    old_description=old_description,
                    new_description=self.description,
                    old_is_active=old_is_active,
                    new_is_active=self.is_active,
                )
            )

    def activate(self) -> None:
        if not self.is_active:
            self.is_active = True
            self._record_event(
                CategoryActivated(
                    category_id=self.id,
                    name=self.name,
                    description=self.description,
                    is_active=self.is_active,
                )
            )

    def deactivate(self) -> None:
        if self.is_active:
            self.is_active = False
            self._add_domain_event(CategoryDeactivated(
                category_id=self.id,
                name=self.name,
                description=self.description,
                is_active=self.is_active
))

    def __str__(self) -> str:
        return f"{self.name} | {self.description} ({'Ativa' if self.is_active else 'Inativa'})"

    def __repr__(self) -> str:
        return f"<Category | {self.name} ({self.id})>"
    
    def _add_domain_event(self, event):
        if not hasattr(self, "events"):
            self.events = []
        self.events.append(event)