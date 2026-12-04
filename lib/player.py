from cores import logger
from cores import database

from models import Player, ItemStack, Statistic, Material, Currency

from lib import item as itemlib
from lib import material

from data import LOOT_TABLES, ITEMS, SLOTS, RACES, JOBS
from data.enums import MaterialName
from data.schema import Item
from data.schema.item import EQUIPMENT, LOOT

def get(player_id: int) -> Player:
    """ 
    取得玩家
    """
    player, _ = Player.get_or_create(id = player_id)
    return player

def get_statistic(player_id: int) -> Statistic:
    """
    取得玩家統計資料
    """
    statistic, _ = Statistic.get_or_create(player = player_id)
    return statistic

def get_currency(player_id: int) -> Currency:
    """
    取得玩家通貨
    """
    currency, _ = Currency.get_or_create(player = player_id)
    return currency

def get_material(player_id: int) -> Material:
    """
    取得玩家材料
    """
    mat, _ = Material.get_or_create(player = player_id)
    return mat

def get_region(player_id: int) -> str:
    """
    取得玩家所在地區
    """
    player, _ = Player.get_or_create(id=player_id)
    return player.region

def get_race(player_id: int) -> str | None:
    """
    取得玩家種族
    """
    player, _ = Player.get_or_create(id=player_id)
    return player.race

def set_race(player_id: int, race_id: str | None) -> bool:
    """
    設定玩家種族，回傳是否成功更新資料庫
    """
    if race_id is not None and race_id not in RACES:
        logger.warning(f"出現未定義的種族: {race_id}")
        return False

    Player.get_or_create(id=player_id)

    with database.atomic():
        updated = (Player
                   .update(race=race_id)
                   .where(Player.id == player_id)
                   .execute())

    if not updated:
        return False

    logger.debug(f"已將玩家 {player_id} 的種族設定為 {race_id}")
    return True

def get_job(player_id: int) -> str | None:
    """
    取得玩家職業
    """
    player, _ = Player.get_or_create(id=player_id)
    return player.job

def set_job(player_id: int, job_id: str | None) -> bool:
    """
    設定玩家職業，回傳是否成功更新資料庫
    """
    if job_id is not None and job_id not in JOBS:
        logger.warning(f"出現未定義的職業: {job_id}")
        return False

    Player.get_or_create(id=player_id)

    with database.atomic():
        updated = (Player
                   .update(job=job_id)
                   .where(Player.id == player_id)
                   .execute())

    if not updated:
        return False

    logger.debug(f"已將玩家 {player_id} 的職業設定為 {job_id}")
    return True

def get_experience_requirement(level: int) -> float:
    """
    取得指定等級所需經驗值
    """
    base = 100
    exponent = 1.5
    addition = 20
    return round(base * (level ** exponent) + level * addition, 1)

def add_experience(player_id: int, amount: int | float):
    """
    增加玩家經驗值並檢查是否符合升級條件
    """
    if amount < 0:
        raise ValueError("經驗值不可為負數")

    if amount == 0:
        return

    with database.atomic():
        Player.get_or_create(id=player_id)

        updated = (Player
                   .update(experience = Player.experience + amount)
                   .where(Player.id == player_id)
                   .execute())

        if updated:
            level_up(player_id)

def level_up(player_id: int) -> tuple[bool, int]:
    """
    檢查並執行玩家升級，返回 (是否升級, 當前等級)
    """
    upgraded = False

    with database.atomic():
        while True:
            player, _ = Player.get_or_create(id=player_id)
            required = get_experience_requirement(player.level)

            if player.experience < required:
                break

            updated = (Player
                       .update(
                           level      = Player.level + 1,
                           experience = Player.experience - required,
                       )
                       .where(Player.id == player_id)
                       .where(Player.level == player.level)
                       .where(Player.experience >= required)
                       .execute())

            if not updated:
                break

            upgraded = True
            logger.info(f"玩家 {player_id} 升級成功，現在等級為 {player.level + 1}")

        current_level = (Player
                         .select(Player.level)
                         .where(Player.id == player_id)
                         .scalar())

    return upgraded, current_level

def equip(player_id: int, item_id: str, slot: str) -> tuple[bool, str]:
    """
    從背包將 1 件物品裝備到對應欄位，返回 (是否成功, 提示訊息)
    """
    item = ITEMS.get(item_id)
    component = item.get(EQUIPMENT) if item else None

    # 沒有裝備元件或未定義可裝備槽位
    if item is None or component is None or component.slot is None:
        return False, "物品無法裝備"

    # 未指定槽位時預設使用裝備本身定義的槽位
    target_slot = slot or component.slot
    if target_slot != component.slot:
        return False, "物品無法裝備到該欄位"

    with database.atomic():
        # 檢查目標欄位是否已裝備相同物品
        current = get_equipped(player_id, target_slot)
        if current is not None and current.item_id == item_id:
            return False, "物品已裝備"

        # 尋找背包中未穿戴的堆疊列
        stack = (ItemStack
                 .select()
                 .where(ItemStack.player == player_id,
                        ItemStack.item_id == item_id,
                        ItemStack.quantity > 0,
                        ItemStack.slot.is_null(True))
                 .order_by(ItemStack.id)
                 .first())
        if stack is None:
            return False, "找不到可裝備的物品"

        # 若目標欄位已有其他裝備，先卸下並堆疊回背包
        if current is not None:
            unequip(player_id, target_slot)

        # 從堆疊移出 1 件至裝備欄位
        if stack.quantity == 1:
            (ItemStack
             .update(slot=target_slot)
             .where(ItemStack.id == stack.id)
             .execute())
        else:
            (ItemStack
             .update(quantity=ItemStack.quantity - 1)
             .where(ItemStack.id == stack.id)
             .execute())
            ItemStack.create(player=player_id, item_id=item_id, quantity=1, slot=target_slot)

    slot_obj  = SLOTS.get(target_slot)
    slot_name = slot_obj.name if slot_obj else target_slot
    return True, f"已將「{item.name}」裝備至{slot_name}。"

def unequip(player_id: int, slot: str) -> tuple[bool, str]:
    """
    卸下指定欄位的物品並堆疊回背包，返回是否成功卸下
    """
    with database.atomic():

        equipped = ItemStack.get_or_none(ItemStack.player == player_id,
                                         ItemStack.slot == slot)
        
        if equipped is None:
            return False, "該欄位目前沒有任何裝備。"

        # 查詢背包中是否有完全同種且未穿戴的堆疊，有的話合併數量，沒有就令 slot = None
        stack = ItemStack.get_or_none(ItemStack.player == player_id,
                                      ItemStack.item_id == equipped.item_id,
                                      ItemStack.slot.is_null(True))
        
        if stack is not None:
            (ItemStack
             .update(quantity=ItemStack.quantity + equipped.quantity)
             .where(ItemStack.item_id == stack.item_id)
             .execute())
            equipped.delete_instance()
        else:
            (ItemStack
             .update(slot=None)
             .where(ItemStack.item_id == equipped.item_id)
             .execute())

    return True, f"已成功卸下「{equipped.item.name}」。"

def get_equipped(player_id: int, slot: str) -> ItemStack | None:
    """
    返回指定裝備欄位的物品
    """
    return (ItemStack
            .select()
            .where(ItemStack.player == player_id, 
                   ItemStack.slot == slot)
            .first())

def get_equipments(player_id: int, unequipped: bool = True) -> list[ItemStack]:
    """
    返回裝備欄, `unequipped` 為 `True` 代表未裝備, `False` 代表已裝備
    """
    query = (ItemStack
             .select()
             .where(ItemStack.player == player_id)
             .where(ItemStack.quantity > 0)
             .where(ItemStack.slot.is_null(unequipped)))
    if unequipped:
        equip_ids = [i.id for i in ITEMS.find(EQUIPMENT)]
        query = query.where(ItemStack.item_id.in_(equip_ids))
    return list(query)

def is_equipped(player_id: int, slot: str) -> bool:
    return get_equipped(player_id, slot) is not None

def open_item(player_id: int, item: Item, times: int = 1) -> tuple[bool, dict]:

    loot = item.get(LOOT)
    if loot is None or not loot.loot_tables:
        return False, None

    # NOTE: 這裡先實作簡易邏輯，之後如果讓 loot_table 可以有多個，則需要再做調整
    loot_table = LOOT_TABLES.get(loot.loot_tables[0])
    if loot_table is None:
        logger.warning(f"找不到物品 {item.id} 的掉落表 {loot.loot_tables[0]}")
        return False, None

    looted = loot_table.roll(times)

    item_lines = []
    for (loot_type, loot_id), quantity in looted.items():
        match loot_type:
            case "material" | "resource":
                if loot_id not in MaterialName:
                    logger.warning(f"未知的材料類型: {loot_id}")
                    continue
                mat = MaterialName(loot_id)
                material.give(player_id, loot_id, quantity)
                # NOTE: 這裡之後改成 description.append(material.get_line(item_id, quantity))
                item_lines.append(f"- {mat.icon}{mat.label} {quantity}")
            case _:
                pass

    itemlib.remove(player_id, item.id, times)

    return True, item_lines

def get_timestamp_daily(player_id: int):
    player: Player
    player, _ = Player.get_or_create(id=player_id)
    return player.timestamp_daily

def set_timestamp_daily(player_id: int, timestamp: float = None):
    Player.get_or_create(id=player_id)
    (Player
    .update(timestamp_daily = timestamp)
    .where(Player.id == player_id)
    .execute())

    if timestamp is None:
        logger.debug(f"成功移除 {player_id} 的每日時間戳記")
    else:
        logger.debug(f"成功保存 {player_id} 的每日時間戳記")

def get_timestamp_voice(player_id: int):
    player: Player
    player, _ = Player.get_or_create(id=player_id)
    return player.timestamp_voice

def set_timestamp_voice(player_id: int, timestamp: float = None):
    Player.get_or_create(id=player_id)
    (Player
    .update(timestamp_voice = timestamp)
    .where(Player.id == player_id)
    .execute())

    if timestamp is None:
        logger.debug(f"成功移除 {player_id} 的語音時間戳記")
    else:
        logger.debug(f"成功保存 {player_id} 的語音時間戳記")