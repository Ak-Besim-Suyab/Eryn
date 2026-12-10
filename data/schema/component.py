class Component:
    """
    元件識別鍵，同時保存該元件由原始資料轉換為元件物件的 `parse` 函數
    """
    def __init__(self, name: str, parse):
        self.name  = name
        self.parse = parse

    def __deepcopy__(self, memo):
        # 元件識別鍵採單例語意，避免 deepcopy 後無法在 ComponentMap 中匹配
        return self

    def __repr__(self):
        return f"<Component `{self.name}`>"

# 所有資料類型 (物品、事件、種族、職業...) 共用的元件註冊表
COMPONENTS: dict[str, Component] = {}

def create(name: str, parse) -> Component:
    """註冊元件，名稱不可重複"""
    if name in COMPONENTS:
        raise ValueError(f"重複註冊的元件名稱: {name}")

    COMPONENTS[name] = Component(name, parse)
    return COMPONENTS[name]


class ComponentMap:
    """
    以元件識別鍵對應元件實例的共用容器
    """
    def __init__(self, data: dict):
        self._data = data

    @classmethod
    def parse(cls, raw: "ComponentMap | dict | None") -> "ComponentMap":
        """將以元件名稱為鍵的原始資料，依 COMPONENTS 定義轉換為 ComponentMap"""
        if isinstance(raw, cls):
            return raw

        data = {}
        for key, value in (raw or {}).items():
            component = COMPONENTS.get(key)
            if component is None:
                raise ValueError(f"不支援的元件類型: {key}")

            data[component] = component.parse({} if value is None else value)

        return cls(data)

    def get(self, type, default=None):
        return self._data.get(type, default)

    def has(self, type) -> bool:
        return type in self._data

    def __iter__(self):
        return iter(self._data.values())

    def items(self):
        return self._data.items()


class Componentized:
    """
    擁有 `components: ComponentMap` 欄位的資料物件共用方法
    """
    components: ComponentMap

    def get(self, type, default=None):
        return self.components.get(type, default)

    def has(self, type) -> bool:
        return self.components.has(type)
