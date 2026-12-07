from .exceptions import ConfigEntryAuthFailed
class ConfigEntry:
    def __init__(self, entry_id="abc", data=None, options=None):
        self.entry_id=entry_id; self.data=data or {}; self.options=options or {}
    def async_on_unload(self, f): pass
    def add_update_listener(self, f): return f
class ConfigFlow: pass
class OptionsFlow: pass
