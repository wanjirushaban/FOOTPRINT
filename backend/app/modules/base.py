from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict


class ModuleResult:
    def __init__(self, module_name: str, status: str, raw_data: Any = None,
                 normalised_data: Any = None):
        self.module_name = module_name
        self.status = status  # success | timeout | error
        self.raw_data = raw_data
        self.normalised_data = normalised_data
        self.returned_at = datetime.utcnow()


class BaseModule(ABC):
    name: str = "base"
    applicable_types: tuple = ()

    @abstractmethod
    async def run(self, identifier_value: str, identifier_type: str) -> ModuleResult:
        """Query the external source and return a ModuleResult."""
        raise NotImplementedError

    def is_applicable(self, identifier_type: str) -> bool:
        return identifier_type in self.applicable_types
