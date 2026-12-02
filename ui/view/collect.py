import discord

from data import LOOT_TABLES
from data.enums import MaterialName, Outcome
from lib import item
from lib.system import reward
from lib.util import dice
from ui.button import INVENTORY_BUTTON, RESOURCE_BUTTON, RollResultButton

collect_messages = {
    Outcome.CRITICAL_SUCCESS : "收集到了非常多資源！",
    Outcome.SUCCESS          : "收集到了一些資源！",
    Outcome.FAILURE          : "什麼都沒找到。",
    Outcome.CRITICAL_FAILURE : "什麼都沒找到，還差點被石頭絆倒。",
}


class CollectResultView(discord.ui.LayoutView):
    def __init__(
        self,
        user   : discord.abc.User,
        result : dice.RollResult,
    ):
        super().__init__(timeout=None)

        self.user   = user
        self.result = result
        self.render()

    def update(self, user: discord.abc.User, result: dice.RollResult):
        """更新使用者與擲骰結果，並重新渲染介面"""
        self.user   = user
        self.result = result
        self.render()

    def render(self):
        container = discord.ui.Container()

        # container.add_item(discord.ui.TextDisplay(content=f"### {self.user.display_name}"))
        container.add_item(
            discord.ui.Section(
                f"你感覺這些碎石似乎能作為不錯的材料，於是你將它們收集起來。",
                accessory=RollResultButton(self.result),
            )
        )

        if self.result.is_success():
            items = roll_item(self.user)
            if items:
                container.add_item(discord.ui.Separator())
                container.add_item(discord.ui.TextDisplay(content="-# 獲得材料\n" + "\n".join(items)))

        self.clear_items()
        self.add_item(container)
        self.add_item(discord.ui.ActionRow(RESOURCE_BUTTON, INVENTORY_BUTTON))


def roll_item(user: discord.abc.User):
    loot_table = LOOT_TABLES.get("rubble")
    if loot_table is None:
        return []

    loots = loot_table.roll()

    items = []
    for (item_type, item_id), quantity in loots.items():
        reward.give(user.id, item_type, item_id, quantity)

        if item_type in ("material", "resource") and item_id in MaterialName:
            mat = MaterialName(item_id)
            items.append(f"{mat.icon} {mat.label} ‧ {quantity}")
        else:
            items.append(f"{item.fmtstr_short(item_id, quantity)}")

    return items
