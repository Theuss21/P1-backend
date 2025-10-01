import uuid
from datetime import datetime
from dataclasses import dataclass, field

@dataclass(frozen=True)
class DomainEvent:
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()), init=False)
    occurred_on: datetime = field(default_factory=datetime.now, init=False)

    def __str__(self):
        return f"[{self.__class__.__name__}] ID: {self.event_id} | Ocorrido em: {self.occurred_on}"
