class BinarySensorEntity:
    @property
    def is_on(self): return None
    @property
    def state(self): return "on" if self.is_on else "off"
