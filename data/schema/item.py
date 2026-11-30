from dataclasses import dataclass, field

from .component import ComponentMap

@dataclass(frozen=True)
class Food:
    saturation: float = 0.0

@dataclass(frozen=True)
class Affix:
    scope: str
    stat: str
    value: int | float
    operator: str = "add"

@dataclass(frozen=True)
class Equipment:
    slot: str | None = None
    affixes: tuple[Affix, ...] = ()

@dataclass(frozen=True)
class Loot:
    loot_tables: tuple[str, ...] = ()

# -------------------------------------------------------

class ItemComponent:
    def __init__(self, name: str, component):
        self.name = name
        self.component = component

    def __deepcopy__(self, memo):
        # 元件識別鍵採單例語意，避免 deepcopy 後無法在 ComponentMap 中匹配
        return self

    def __repr__(self):
        return f"<ItemComponent `{self.name}`>"

COMPONENTS: dict[str, ItemComponent] = {}

def create(name: str, component) -> ItemComponent:
    COMPONENTS[name] = ItemComponent(name, component)
    return COMPONENTS[name]

FOOD      = create("food",      lambda raw: Food(**raw))
LOOT      = create("loot",      lambda raw: Loot(loot_tables=tuple(raw.get("loot_tables") or [])))
EQUIPMENT = create("equipment", lambda raw: Equipment(slot=raw.get("slot"), affixes=tuple(Affix(**a) for a in (raw.get("affixes") or []))))
AFFIX     = create("affix",     lambda raw: Affix(**raw))

# -------------------------------------------------------

@dataclass
class Item:
    id: str
    serial: float    = 9999.9
    name: str        = "未知物品"
    description: str = "沒有任何描述"
    tooltip: str     = "無"
    icon: str        = "📦"

    tags: list[str] | None   = field(default_factory=list)
    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def has_tags(self, *tags) -> bool:
        return set(tags).issubset(self.tags)

    def get(self, type, default=None):
        return self.components.get(type, default)

    def has(self, type) -> bool:
        return self.components.has(type)
