import discord
from discord import ui

from data import SLOTS, ITEMS
from data.schema.item import EQUIPMENT

from lib import inventory, item, player

from ui.view import Page


def _build_notice_view(message: str) -> ui.LayoutView:
    """建立僅包含文字提示的容器視圖"""
    container = ui.Container()
    container.add_item(ui.TextDisplay(content=message))

    notice = ui.LayoutView()
    notice.add_item(container)
    return notice


class EquipmentView(Page):
    def __init__(self, user: discord.abc.User):
        super().__init__(user = user, timeout = None)

    def render(self):
        rows, page, total_pages = inventory.get_equip_page(self.page, self.user.id)

        self.page = page
        self.total_pages = total_pages

        # 創建容器
        container = ui.Container()
        container.add_item(ui.TextDisplay(content = f"## {self.user.display_name} 裝備"))
        container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

        for slot_key, item_id in rows:

            # 解析欄位
            key, _, _ = slot_key.partition(":")
            slot = SLOTS.get(key)

            if slot is None:
                continue

            if item_id is None:
                container.add_item(
                    ui.Section(
                        f"{slot.name}：空", 
                        accessory=EquipButton(slot.id)
                    )
                )
            else:
                container.add_item(
                    ui.Section(
                        f"{slot.name}：{item_id}", 
                        accessory=UnequipButton(slot_key)
                    )
                )

        container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))
        container.add_item(self.page_action(self.total_pages))

        self.clear_items()
        self.add_item(container)

class EquipButton(ui.Button):
    def __init__(self, slot: str):
        super().__init__(label = "裝備", style = discord.ButtonStyle.secondary)

        self.slot = slot

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=EquipmentChooseView(interaction.user, self.slot))

class UnequipButton(ui.Button):
    def __init__(self, slot: str):
        super().__init__(label="卸下", style=discord.ButtonStyle.secondary)
        self.slot = slot

    async def callback(self, interaction: discord.Interaction):
        if isinstance(self.view, Page) and interaction.user.id != self.view.user.id:
            await interaction.response.send_message(
                view=_build_notice_view("這不是你的裝備欄。"),
                ephemeral=True,
            )
            return

        success = player.unequip(interaction.user.id, self.slot)
        if not success:
            await interaction.response.send_message(
                view=_build_notice_view("該欄位目前沒有裝備可卸下。"),
                ephemeral=True,
            )
            return

        if isinstance(self.view, Page):
            v = self.view
            v.render()
            await interaction.response.edit_message(view=v)
        else:
            await interaction.response.send_message(
                view=_build_notice_view("已成功卸下裝備。"),
                ephemeral=True,
            )

class EquipmentChooseView(Page):
    def __init__(self, user: discord.abc.User, slot: str):
        self.slot = slot
        super().__init__(user=user, timeout=None)

    def render(self):
        # 依 EQUIPMENT 元件的 slot 篩選可裝備於此欄位的物品 ID 列表
        item_ids = [
            i.id for i in ITEMS.find(EQUIPMENT)
            if (eq := i.get(EQUIPMENT)) is not None and eq.slot == self.slot
        ]

        # 取得符合分類的物品
        rows, page, total_pages = inventory.get_page(self.page, self.user.id, item_ids)

        self.page        = page
        self.total_pages = total_pages

        container = ui.Container()
        container.add_item(ui.TextDisplay(content=f"## {self.user.display_name} 裝備"))
        container.add_item(ui.Separator(spacing=discord.SeparatorSpacing.large))

        if not rows:
            container.add_item(ui.TextDisplay(content="> *背包中沒有可裝備於此欄位的物品。*"))
        else:
            for row in rows:
                line = item.summary_line(row.item_id, row.quantity)
                container.add_item(
                    ui.Section(line, accessory=QuickEquipButton(self.user, row.item_id, self.slot))
                )

        container.add_item(self.page_action(self.total_pages))

        self.clear_items()
        self.add_item(container)

class QuickEquipButton(ui.Button):
    def __init__(
        self,
        user    : discord.abc.User,
        item_id : str,
        slot    : str,
    ):
        super().__init__(
            label="快速裝備",
            style=discord.ButtonStyle.secondary,
        )

        self.user    = user
        self.item_id = item_id
        self.slot    = slot

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.user.id:
            await interaction.response.send_message(
                view=_build_notice_view("這不是你的裝備欄。"),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        success, msg = player.equip(self.user.id, self.item_id, self.slot)

        if success and isinstance(self.view, Page):
            v = self.view
            v.render()
            await interaction.edit_original_response(view=v)

        await interaction.followup.send(view=_build_notice_view(msg), ephemeral=True)