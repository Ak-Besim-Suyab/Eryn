from .registry import (
    SKILLS,
    REGIONS,
    ITEMS,
    EVENTS,
    SLOTS,
    CONTAINERS, 
    ROLES,
    LOOT_TABLES,
    LINES,
    RACES,
    JOBS,
)

# 告訴所有導入此模組的函式庫該模組包含哪些函式庫
__all__ = [
    "SKILLS",
    "REGIONS",
    "ITEMS",
    "EVENTS",
    "SLOTS",
    "CONTAINERS",
    "ROLES",
    "LOOT_TABLES",
    "LINES",
    "RACES",
    "JOBS",
]

# 用法: 
# from data imort DATA_OBJECT
# data = DATA_OBJECT.get(name)