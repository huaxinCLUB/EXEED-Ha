class SensorEntity:
    @property
    def native_value(self): return None
    @property
    def state(self): return self.native_value
