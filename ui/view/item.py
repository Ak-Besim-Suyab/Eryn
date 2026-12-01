import discord
from discord import ui

from lib import player, view

from data.schema import Item
from data.schema.item import EQUIPMENT, FOOD, LOOT

from models import ItemStack


def _build_notice_view(message: str) -> ui.LayoutView:
    """建立僅包含文字提示的容器視圖"""
    container = ui.Container()
    container.add_item(ui.TextDisplay(content=message))

    notice = ui.LayoutView()
    notice.add_item(container)
    return notice


class ItemView(ui.LayoutView):
    def __init__(self, user: discord.abc.User, row: ItemStack):
        super().__init__(timeout = None)
        self.user = user
        self.row  = row
        self.render()

    def render(self):
        # 重新獲取背包中未穿戴的物品堆疊
        item = self.row.item
        stack = ItemStack.get_or_none(ItemStack.player == self.user.id,
                                      ItemStack.item_id == self.row.item_id,
                                      ItemStack.slot.is_null(True))
        
        quantity = stack.quantity if stack else 0

        # 建構容器
        container = ui.Container()

        # 檢查背包內物品是否已為空
        if stack is None or quantity <= 0:

            is_equipped = (ItemStack
                           .select()
                           .where(ItemStack.player == self.user.id,
                                  ItemStack.item_id == self.row.item_id,
                                  ItemStack.slot.is_null(False))
                           .exists())
           
            container.add_item(ui.TextDisplay(content=f"> *「{item.name}」裝備中*" if is_equipped else f"> *你已不再擁有{item.name}*"))

            self.clear_items()
            self.add_item(container)
            return

        container.add_item(ui.TextDisplay(content = f"## {item.icon} {item.name} ‧ {quantity}"))
        container.add_item(ui.Separator(spacing = discord.SeparatorSpacing.large))
        container.add_item(ui.TextDisplay(content = f"{item.description}"))
        container.add_item(ui.Separator(spacing = discord.SeparatorSpacing.large))
        container.add_item(ui.ActionRow(UseSelect(item, quantity)))

        self.clear_items()
        self.add_item(container)

class UseSelect(ui.Select):
    """ 這個選單用於對物品使用什麼動作
    """
    def __init__(self, item: Item, quantity: int):
        self.item     = item
        self.quantity = quantity

        # 蒐集物品可執行行動
        placeholder = "要做什麼？"
        disabled    = False

        actions = []
        if item.has(EQUIPMENT): actions.append(("裝備", "equip"))
        if item.has(LOOT):      actions.append(("開啟", "loot"))
        if item.has(FOOD):      actions.append(("使用", "consume"))

        # 印出行動
        options = [discord.SelectOption(label = label, value = value) for label, value in actions]

        # 若沒有任何行動, 印出空行動, 避免空選項報錯
        if not options:
            placeholder = "沒有可用行動"
            disabled = True
            
            options.append(discord.SelectOption(label = "null", value = "null"))
        
        super().__init__(
            placeholder = placeholder,
            min_values = 1,
            max_values = 1,
            options = options,
            disabled = disabled
        )

    async def callback(self, interaction: discord.Interaction):
        if isinstance(self.view, ItemView) and interaction.user.id != self.view.user.id:
            await interaction.response.send_message(
                view=_build_notice_view(f"這個背包屬於 {self.view.user.mention}。"),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        match self.values[0]:
            case "equip":
                equipment = self.item.get(EQUIPMENT)
                slot = equipment.slot if equipment else None
                success, msg = player.equip(interaction.user.id, self.item.id, slot)

                if success and self.view is not None:
                    v = self.view
                    v.render()
                    await interaction.edit_original_response(view=v)

                await interaction.followup.send(view=_build_notice_view(msg), ephemeral=True)

            case "loot":
                contents = {
                    "display_name": interaction.user.display_name,
                    "item_name": self.item.name,
                }

                success, item_lines = player.open_item(interaction.user.id, self.item, 1)

                if not success:
                    await interaction.followup.send(view=view.create("open_fail", **contents))
                    return

                descriptions = [f"**獲得物品：**"]
                descriptions.extend(item_lines)

                contents.update({"descriptions": "\n".join(descriptions)})

                v = self.view
                v.render()

                await interaction.edit_original_response(view=v)
                await interaction.followup.send(view=view.create("open_success", **contents))

            case _:
                await interaction.followup.send(
                    view=_build_notice_view(f"> *你拿起{self.item.name}，但似乎什麼事也不能做。*"),
                    ephemeral=True,
                )