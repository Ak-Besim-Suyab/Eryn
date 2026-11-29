"""
地圖資料物件
id          : 地圖識別碼
name        : 地圖顯示名稱
description : 地圖描述
cost        : 移動到其他位置的花費
loot_table  : 各技能對應的戰利品表名稱
events      : 該地區可能觸發的事件與權重列表
role_id     : 移動到該地區時給予的 Discord 身分組 ID
"""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class RegionEvent:
    id: str
    weight: int = 100

@dataclass
class Region:
    id: str
    name: str
    description: str
    cost: dict[str, int] | None = None
    loot_table: dict[str, str] | None = None
    events: list[RegionEvent] = field(default_factory=list)
    role_id: int | None = None

    def __post_init__(self):
        if not self.events:
            self.events = []
        else:
            self.events = [
                RegionEvent(**event) if isinstance(event, dict) else event
                for event in self.events
            ]