from dataclasses import dataclass, field

from .component import ComponentMap

@dataclass(frozen=True)
class Attribute:
    str: int = 0
    con: int = 0
    dex: int = 0
    per: int = 0
    int: int = 0
    cha: int = 0

    def __repr__(self):
        return f"<Attribute str={self.str} con={self.con} dex={self.dex} per={self.per} int={self.int} cha={self.cha}>"

    # def __add__(self, other: 'Attribute') -> 'Attribute':
    #     return Attribute(
    #         str=self.str + other.str,
    #         con=self.con + other.con,
    #         dex=self.dex + other.dex,
    #         per=self.per + other.per,
    #         int=self.int + other.int,
    #         cha=self.cha + other.cha,
    #     )


class Modifiers:
    def __init__(self, name: str, parse):
        self.name  = name
        self.parse = parse

    def __deepcopy__(self, memo):
        # 元件識別鍵採單例語意，避免 deepcopy 後無法在 ComponentMap 中匹配
        return self

    def __repr__(self):
        return f"<Modifiers `{self.name}`>"

MODIFIERS: dict[str, Modifiers] = {}

def create(name: str, parse) -> Modifiers:
    MODIFIERS[name] = Modifiers(name, parse)
    return MODIFIERS[name]

ATTRIBUTES = create("attributes", lambda raw: Attribute(**(raw or {})))

# -------------------------------------------------------

@dataclass(frozen=True)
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

@dataclass(frozen=True)
class Job:
    id   : str
    name : str
    
    modifiers: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def get(self, type, default=None):
        return self.modifiers.get(type, default)

    def has(self, type) -> bool:
        return self.modifiers.has(type)