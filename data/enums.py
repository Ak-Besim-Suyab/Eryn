from enum import IntEnum, StrEnum, auto

class MaterialName(StrEnum):
    FOOD  = auto()
    WOOD  = auto()
    STONE = auto()
    IRON  = auto()

    @property
    def label(self) -> str:
        return {
            self.FOOD  : "食物",
            self.WOOD  : "木材",
            self.STONE : "石材",
            self.IRON  : "鐵",
        }[self]

    @property
    def icon(self) -> str:
        return {
            self.FOOD  : "🥩",
            self.WOOD  : "🪵",
            self.STONE : "🪨",
            self.IRON  : "<:iron:1573435315522248725>",
        }[self]

class CurrencyName(StrEnum):
    VIN = auto()

class BuildingName(StrEnum):
    SANCTUARY = auto()

class AttributeName(StrEnum):
    STRENGTH     = auto()
    CONSTITUTION = auto()
    DEXTERITY    = auto()
    PERCEPTION   = auto()
    INTELLIGENCE = auto()
    CHARISMA     = auto()
    LUCK         = auto()
    SANITY       = auto()
    KARMA        = auto()

    @property
    def label(self) -> str:
        return {
            self.STRENGTH     : "力量",
            self.CONSTITUTION : "體質",
            self.DEXTERITY    : "敏捷",
            self.PERCEPTION   : "感知",
            self.INTELLIGENCE : "智力",
            self.CHARISMA     : "魅力",
            self.LUCK         : "幸運",
            self.SANITY       : "理智",
            self.KARMA        : "善惡",
        }[self]

    @property
    def field(self) -> str:
        return {
            self.STRENGTH     : "str",
            self.CONSTITUTION : "con",
            self.DEXTERITY    : "dex",
            self.PERCEPTION   : "per",
            self.INTELLIGENCE : "int",
            self.CHARISMA     : "cha",
            self.LUCK         : "luck",
            self.SANITY       : "sanity",
            self.KARMA        : "karma",
        }[self]

class TagName(StrEnum):
    FISHING_ROD = auto()
    HELMET      = auto()

    @property
    def label(self) -> str:
        return {
            self.FISHING_ROD : "釣竿",
            self.HELMET      : "頭盔",
        }[self]

class Outcome(IntEnum):
    CRITICAL_FAILURE = 0
    FAILURE          = 1
    SUCCESS          = 2
    CRITICAL_SUCCESS = 3

    @property
    def label(self) -> str:
        return {
            self.CRITICAL_FAILURE : "大失敗",
            self.FAILURE          : "失敗",
            self.SUCCESS          : "成功",
            self.CRITICAL_SUCCESS : "大成功",
        }[self]