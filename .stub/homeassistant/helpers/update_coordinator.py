from typing import Any, Generic, TypeVar
T = TypeVar("T")
class CoordinatorEntity(Generic[T]):
    def __init__(self, coordinator): self.coordinator=coordinator
    @property
    def available(self): return self.coordinator.last_update_success
    def async_write_ha_state(self): pass
class DataUpdateCoordinator(Generic[T]):
    def __init__(self,*a,**k): pass
class UpdateFailed(Exception): pass
