from data import ITEMS, SLOTS
from data.schema.component import Component
from data.schema.item import UseContext

from cores.logger import logger
from cores.database import database

from models.player import Player
from models.item_stack import ItemStack

def is_valid(item_id: str, amount: int) -> bool:
    """ 
    驗證物品與數量是否合法
    """
    item = ITEMS.get(item_id)
    
    if item is None:
        logger.warning(f"警告，出現未定義或名稱錯誤的物品: {item_id}")
        return False

    if amount <= 0:
        logger.warning(f"警告，數量必須為正整數: {amount}")
        return False
    
    return True

def give(player_id: int, item_id: str, amount: int = 1) -> bool:
    """給予玩家物品並堆疊於未穿戴欄位，返回是否成功"""
    if not is_valid(item_id, amount):
        return False

    # 確保玩家存在
    Player.get_or_create(id=player_id)

    with database.atomic():
        entry, _ = ItemStack.get_or_create(
            player=player_id,
            item_id=item_id,
            slot=None,
            defaults={"quantity": 0},
        )

        (ItemStack
            .update(quantity=ItemStack.quantity + amount)
            .where(ItemStack.id == entry.id)
            .execute())

    logger.debug(f"成功給予 {player_id} {amount} {item_id} (item)")
    return True

def remove(player_id: int, item_id: str, amount: int = 1) -> tuple[bool, int]:
    """移除玩家物品，回傳是否移除成功以及運算後的持有數量
    """
    if not is_valid(item_id, amount):
        return False, 0
    
    with database.atomic():
        entry = ItemStack.get_or_none(
            ItemStack.player == player_id,
            ItemStack.item_id == item_id,
            ItemStack.slot.is_null(True),
        )

        if entry is None or entry.quantity < amount:
            return False, entry.quantity if entry else 0

        if entry.quantity == amount:
            entry.delete_instance()
            return True, 0

        (ItemStack
            .update(quantity=ItemStack.quantity - amount)
            .where(ItemStack.id == entry.id)
            .execute())

        logger.debug(f"成功移除 {player_id} {amount} {item_id} (item)")
        
        return True, ItemStack.get_by_id(entry.id).quantity

def fmtstr_short(item_id: str, quantity: int):
    item = ITEMS.get(item_id)
    return f"{item.icon} {item.name} ‧ {quantity}" if is_valid(item_id, quantity) else f"❓ {item_id} ‧ {quantity}"

# function for formatting item display.
def summary_line(item_id: str, quantity: int) -> str:
    """ 
    搜尋物品表並返回訊息用的文字字串，僅包含數量、圖示和顯示名稱。
    """
    item = ITEMS.get(item_id)
    if item is None:
        logger.warning(f"背包內存在未定義的道具: {item_id}")
        return f"{quantity} ❓ {item_id}"

    lines = [
        f"**{item.icon} {item.name} ‧ {quantity}**",
        f"> -# {item.tooltip}",
    ]

    return "\n".join(lines)

async def use(ctx: UseContext, component: Component) -> bool:
    """依元件執行物品的使用行為，回傳是否使用成功"""
    item    = ITEMS.get(ctx.stack.item_id)
    comp    = item.get(component) if item else None
    handler = getattr(comp, "on_use", None)

    if handler is None:
        return False

    return await handler(ctx)

def equip_sort_key(row: ItemStack) -> tuple[int, str]:
    """
    這個函式用於返回物品可裝備欄位的序列號碼, 用於裝備欄位排序
    """
    slot = SLOTS.get(row.slot)
    return (slot.serial if slot else 99, row.item_id)