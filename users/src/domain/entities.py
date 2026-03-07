"""Entidades del dominio User."""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class User:
    """Agregado raíz: Usuario."""

    id: UUID
    email: str
    full_name: str
    password_hash: str
    created_at: datetime
    updated_at: datetime

    def update_profile(self, full_name: str | None = None, email: str | None = None) -> None:
        """Actualiza nombre o email. Mantiene inmutabilidad del agregado."""
        if full_name is not None:
            self.full_name = full_name
        if email is not None:
            self.email = email
        self.updated_at = datetime.utcnow()
