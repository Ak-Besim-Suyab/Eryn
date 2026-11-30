import random

from data import REGIONS, LINES, LOOT_TABLES, EVENTS
from data.schema import Event, LootTable

from models import Player

def get_name(region: str) -> str:
    reg = REGIONS.get(region)
    return reg.name

def get_loot_table(region_id: str, skill: str) -> LootTable | None:
    """
    依據地區與技能名稱取得對應的戰利品表
    """
    reg = REGIONS.get(region_id)
    if not reg or not reg.loot_table:
        return None
    
    table_name = reg.loot_table.get(skill)
    if not table_name:
        return None

    return LOOT_TABLES.get(table_name)

def roll_event(region_id: str) -> Event | None:
    """
    依據地區設定的事件權重隨機抽取一個事件，若該地區沒有可觸發的事件則返回 None
    """
    reg = REGIONS.get(region_id)
    if not reg or not reg.events:
        return None

    weights = [entry.weight for entry in reg.events]
    chosen = random.choices(reg.events, weights=weights, k=1)[0]
    return EVENTS.get(chosen.id)

def move(player_id: int, region: str) -> tuple[bool, str]:
    # 取得玩家
    player, _ = Player.get_or_create(id=player_id)

    # 取得地圖物件
    reg = REGIONS.get(region)

    # 如果移動位置與目前所在位置相同，返回失敗與關聯訊息
    if player.region == region:
        line = (LINES
                .get("move_fail")
                .random(region_name=reg.name))
        return False, line

    # 更新玩家地圖位置
    (Player
     .update(region=region)
     .where(Player.id == player_id)
     .execute())

    return True, "成功到達"    

def get_cost(region_from: str, region_to: str) -> int:
    reg = REGIONS.get(region_from)
    cost = reg.cost.get(region_to)
    return cost if cost else 15