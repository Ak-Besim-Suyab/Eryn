import discord
from dataclasses import dataclass, field

from .component import ComponentMap

@dataclass
class ComponentEvent:
    id: str

@dataclass
class ButtonEvent(ComponentEvent):
    interaction: discord.Interaction
    custom_id: str

@dataclass
class SelectEvent(ComponentEvent):
    interaction: discord.Interaction
    values: list
    custom_id: str

# -------------------------------------------------------

@dataclass(frozen=True)
class Attribute:
    name: str
    value: int

@dataclass(frozen=True)
class Choice:
    action      : str
    label       : str
    emoji       : str | None = None
    description : str | None = None
    requirement : dict | None = None

class ChoiceComponent:
    def __init__(self, name: str, component):
        self.name = name
        self.component = component

    def __repr__(self):
        return f"<ChoiceComponent `{self.name}`>"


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

# -------------------------------------------------------

@dataclass
class Event:
    """
    遊戲事件資料物件
    """
    id: str
    text: str  = ""
    image: str | None = None
    title: str = ""

    tags: list[str]          = field(default_factory=list)
    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def has_tags(self, *tags) -> bool:
        return set(tags).issubset(self.tags)

    def get(self, type, default=None):
        return self.components.get(type, default)

    def has(self, type) -> bool:
        return self.components.has(type)
