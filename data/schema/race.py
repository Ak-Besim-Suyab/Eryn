from dataclasses import dataclass, field

from .component import ComponentMap, Componentized, create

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


ATTRIBUTES = create("attributes", lambda raw: Attribute(**(raw or {})))

# -------------------------------------------------------

@dataclass(frozen=True)
class ProfileOption(Componentized):
    """
    種族、職業等角色選項共用資料基底
    """
    id          : str
    name        : str
    outline     : str = ""
    description : str = ""

    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))

@dataclass(frozen=True)
class Race(ProfileOption):
    """
    種族資料物件
    """

@dataclass(frozen=True)
class Job(ProfileOption):
    """
    職業資料物件
    """