""" 此函式庫用於定義資料註冊物件
"""
from copy import deepcopy
from dataclasses import fields
from typing import Callable, Generic, Iterator, TypeVar

from lib.util import file
from cores import logger

from data.schema import (
    Container,
    Role,
    Region,
    Item,
    Event,
    ComponentMap,
    Slot,
    LootTable,
    Line,
    Race,
    Job,
    Skill,
)

T = TypeVar("T")

class Storage(Generic[T]):
    """
    資料儲存庫，讀取 `path` 底下的所有檔案並轉換為 `schema` 物件，
    若 `schema` 的 `components` 欄位型別為 ComponentMap，載入時會自動將其轉換為元件。
    """
    def __init__(self, path: str, schema: type[T]):
        self._path = path
        self._schema = schema
        self._storage: dict[str, T] = {}

        self._has_components = any(
            f.name == "components" and f.type is ComponentMap
            for f in fields(schema)
        )

        self.load()

    def __contains__(self, key) -> bool:
        return key in self._storage

    def __iter__(self) -> Iterator[T]:
        for data in self._storage.values():
            yield deepcopy(data)

    def load(self):
        raw = file.load_dir(self._path)
        if not raw:
            logger.warning(f"路徑所取得的資料為空: {self._path}")

        self._storage = {name: self._build(data) for name, data in raw.items()}

    def _build(self, data: dict) -> T:
        data = dict(data)
        if self._has_components:
            data["components"] = ComponentMap.parse(data.get("components"))

        return self._schema(**data)

    # 取得單筆資料
    def get(self, name: str) -> T | None:
        obj = self._storage.get(name)
        return deepcopy(obj) if obj else None

    # 取得所有資料
    def get_all(self) -> list[T]:
        return list(self)

    # 取得符合條件的所有資料
    def where(self, predicate: Callable[[T], bool]) -> list[T]:
        return [deepcopy(data) for data in self._storage.values() if predicate(data)]

    def find(self, component=None, **filters) -> list[T]:
        """
        返回符合條件的所有資料，`component` 為指定的元件識別鍵，`filters` 為欄位名稱與值。
        例如: `ITEMS.find(EQUIPMENT)`、`ROLES.find(category="food")`
        """
        return self.where(lambda data:
            (component is None or data.has(component))
            and all(getattr(data, key) == value for key, value in filters.items())
        )
# ----
# 註冊資料物件, 讓其他函式庫可以直接導入使用
# ----
SKILLS      = Storage("data/skills",      Skill)
REGIONS     = Storage("data/regions",     Region)
ITEMS       = Storage("data/items",       Item)
EVENTS      = Storage("data/event",       Event)
SLOTS       = Storage("data/slots",       Slot)
CONTAINERS  = Storage("data/containers",  Container)
ROLES       = Storage("data/roles",       Role)
LOOT_TABLES = Storage("data/loot_tables", LootTable)
LINES       = Storage("data/lines",       Line)
RACES       = Storage("data/races",       Race)
JOBS        = Storage("data/jobs",        Job)