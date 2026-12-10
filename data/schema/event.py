import discord
from dataclasses import dataclass, field

from data.enums import TagName

from .component import ComponentMap, Componentized, create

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
class HasItem:
    item_id  : str
    quantity : int

    def describe(self) -> str:
        from data import ITEMS

        item = ITEMS.get(self.item_id)
        name = item.name if item else self.item_id
        return f"需要物品「{name}」×{self.quantity}" if self.quantity > 1 else f"需要物品「{name}」"

@dataclass(frozen=True)
class HasEquipment:
    tags: tuple[str, ...]

    def describe(self) -> str:
        tags = "、".join(TagName(tag).label for tag in self.tags)
        return f"需要裝備任意{tags}"

Condition = HasItem | HasEquipment

@dataclass(frozen=True)
class Choice:
    action       : str
    label        : str
    emoji        : str = "<:bundle:1470216682260791449>"
    description  : str | None = None
    requirements : tuple[Condition, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "requirements", parse_requirement(self.requirements))

def _item(raw: dict) -> tuple[Condition, ...]:
    return tuple(HasItem(item_id=item_id, quantity=quantity) for item_id, quantity in raw.items())

def _equipment(raw: str | list[str] | tuple[str, ...]) -> tuple[Condition, ...]:
    tags = (raw,) if isinstance(raw, str) else tuple(raw)
    return (HasEquipment(tags=tags),)

CONDITION_PARSERS = {
    "item"      : _item,
    "equipment" : _equipment,
}

def parse_requirement(raw: dict | tuple[Condition, ...] | None) -> tuple[Condition, ...]:
    """將原始需求資料轉換為 Condition 元組"""
    if not raw:
        return ()
    if isinstance(raw, tuple):
        return raw

    result = []
    for key, value in raw.items():
        parse = CONDITION_PARSERS.get(key)
        if parse is None:
            raise ValueError(f"不支援的條件類型: {key}")
            
        result.extend(parse(value))
    
    return tuple(result)

@dataclass
class EventEntity(Componentized):
    id          : str
    name        : str
    description : str          = ""
    loot_tables : tuple[str, ...] = ()
    components  : ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def __post_init__(self):
        self.loot_tables = tuple(self.loot_tables) if self.loot_tables else ()
        self.components  = ComponentMap.parse(self.components)

# -------------------------------------------------------

CHOICE = create("choice", lambda raw: tuple(Choice(**choice) for choice in raw or ()))
ENTITY = create("entities", lambda raw: tuple(EventEntity(**entity) for entity in raw or ()))

# -------------------------------------------------------

@dataclass
class Event(Componentized):
    """
    遊戲事件資料物件
    """
    id          : str
    text        : str        = ""
    description : str        = ""
    lore        : str        = ""
    image       : str | None = None
    title       : str | None = None
    timeout     : int        = 600

    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))
