class ComponentMap:
    """
    以元件識別鍵對應元件實例的共用容器
    """
    def __init__(self, data: dict):
        self._data = data

    def get(self, type, default=None):
        return self._data.get(type, default)

    def has(self, type) -> bool:
        return type in self._data
