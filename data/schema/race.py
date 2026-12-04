from dataclasses import dataclass, field

from .component import ComponentMap

# 裝備欄位與對應名稱
SLOT_CACHES = {
    "main_hand": "主手",
    "off_hand" : "副手",
    "ammo"     : "彈藥",
    "head"     : "頭"  ,
    "body"     : "身體",
    "arms"     : "手"  ,
    "belt"     : "腰帶",
    "legs"     : "腿"  ,
    "feet"     : "腳"  ,
    "earring"  : "耳環",
    "necklace" : "項鍊",
    "ring"     : "戒指",
    None       : "無",
}

@dataclass(frozen=True)
class Attribute:
    str: int = 0
    con: int = 0
    dex: int = 0
    per: int = 0
    int: int = 0
    cha: int = 0


class RaceModifiers:
    def __init__(self, name: str, parse):
        self.name  = name
        self.parse = parse

    def __deepcopy__(self, memo):
        # 元件識別鍵採單例語意，避免 deepcopy 後無法在 ComponentMap 中匹配
        return self

    def __repr__(self):
        return f"<RaceModifiers `{self.name}`>"

MODIFIERS: dict[str, RaceModifiers] = {}

def create(name: str, parse) -> RaceModifiers:
    MODIFIERS[name] = RaceModifiers(name, parse)
    return MODIFIERS[name]

ATTRIBUTES = create("attributes", lambda raw: Attribute(**(raw or {})))

# -------------------------------------------------------

@dataclass
class Race:
    """
    種族資料物件
    """
    id   : str
    name : str

    modifiers: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def get(self, type, default=None):
        return self.modifiers.get(type, default)

    def has(self, type) -> bool:
        return self.modifiers.has(type)

