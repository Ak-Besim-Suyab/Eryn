import discord
from discord import ui

from lib import item as itemlib

from data.schema import Item
from data.schema.component import COMPONENTS
from data.schema.item import UseContext

from models import ItemStack

from ui.view import NoticeView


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

        actions = item.actions()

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
                view=NoticeView(f"這個背包屬於 {self.view.user.mention}。"),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        component = COMPONENTS.get(self.values[0])
        stack     = ItemStack.get_or_none(ItemStack.player == interaction.user.id,
                                          ItemStack.item_id == self.item.id,
                                          ItemStack.slot.is_null(True))

        if component is None or stack is None:
            await interaction.followup.send(
                view=NoticeView(f"> *你拿起{self.item.name}，但似乎什麼事也不能做。*"),
                ephemeral=True,
            )
            return

        # 由元件自行處理使用行為與回覆訊息，成功後重新整理物品視圖
        success = await itemlib.use(UseContext(interaction=interaction, stack=stack), component)

        if success and self.view is not None:
            v = self.view
            v.render()
            await interaction.edit_original_response(view=v)