from functools import singledispatch

from data import ITEMS
from data.schema import (
    Condition,
    HasItem,
    HasEquipment,
)

from models import ItemStack

from lib import player

from cores import logger

def check_all(conditions: tuple[Condition, ...], player_id: int) -> tuple[bool, str]:
    """
    檢查所有條件是否都通過
    """
    for condition in conditions:
        success, msg = check(condition, player_id)
        if not success:
            return False, msg

    return True, ""

@singledispatch
def check(condition: Condition, player_id: int) -> tuple[bool, str]:
    """
    檢查單一條件是否通過
    """
    logger.error(f"不支援的條件類型: {type(condition)}")
    return False, "不支援的條件類型"

@check.register
def _(condition: HasItem, player_id: int) -> tuple[bool, str]:
    owned = (ItemStack
             .select()
             .where(ItemStack.player == player_id, 
                    ItemStack.item_id == condition.item_id,
                    ItemStack.quantity >= condition.quantity)
             .execute())
    
    return (True, "") if owned else (False, "你身上沒有所需或足夠的物品。")

@check.register
def _(condition: HasEquipment, player_id: int) -> tuple[bool, str]:
    equipped = player.get_equipments(player_id=player_id, unequipped=False)

    # 蒐集玩家目前所有已穿戴裝備的標籤
    equipped_tags = set()
    for row in equipped:
        item = ITEMS.get(row.item_id)
        if item and item.tags:
            equipped_tags.update(item.tags)

    if not set(condition.tags).issubset(equipped_tags):
        return False, "你沒有穿戴需要的裝備。"

    return True, ""