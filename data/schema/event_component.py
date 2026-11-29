from dataclasses import dataclass

@dataclass(frozen=True)
class Choice:
    action: str
    label: str

# -------------------------------------------------------

class EventComponent:
    def __init__(self, name: str, component):
        self.name = name
        self.component = component

    def __deepcopy__(self, memo):
        # 元件識別鍵採單例語意，避免 deepcopy 後無法在 ComponentMap 中匹配
        return self

    def __repr__(self):
        return f"<EventComponent `{self.name}`>"

EVENT_COMPONENTS: dict[str, EventComponent] = {}

def create(name: str, component) -> EventComponent:
    EVENT_COMPONENTS[name] = EventComponent(name, component)
    return EVENT_COMPONENTS[name]

def _parse_choices(raw) -> tuple[Choice, ...]:
    """將原始選項資料轉換為 Choice 元組"""
    if not raw:
        return ()
    if isinstance(raw, dict):
        return (Choice(**raw),)
    return tuple(Choice(**choice) for choice in raw)

CHOICE = create("choice", _parse_choices)
