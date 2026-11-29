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

# -------------------------------------------------

@dataclass
class Event:
    """
    遊戲事件資料物件
    """
    id: str
    text: str  = ""
    title: str = ""

    tags: list[str]          = field(default_factory=list)
    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def has_tags(self, *tags) -> bool:
        return set(tags).issubset(self.tags)

    def get(self, type, default=None):
        return self.components.get(type, default)

    def has(self, type) -> bool:
        return self.components.has(type)