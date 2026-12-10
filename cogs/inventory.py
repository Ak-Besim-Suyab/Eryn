"""
背包功能模組，包含 /背包 指令、InventoryView 視圖與物品按鈕元件。
"""
import discord
from discord import app_commands, ui
from discord.ext import commands

from lib.inventory import get_page
from lib.item import summary_line
from models import ItemStack
from ui.view import Page
from ui.view.item import ItemView


class InventoryCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="背包", description="查看背包")
    async def inventory(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=InventoryView(interaction.user))

    # 背包按鈕的元件事件監聽
    @commands.Cog.listener()
    async def on_interaction(self, interaction: discord.Interaction):
        # 檢查互動類型是否為元件，並確認有資料存在
        if interaction.type != discord.InteractionType.component or interaction.data is None:
            return

        # 檢查元件類型是否為 button
        if interaction.data.get("component_type") != 2:
            return

        # 檢查按鈕 custom_id 是否為 inventory
        if interaction.data.get("custom_id") == "inventory":
            await interaction.response.send_message(view=InventoryView(interaction.user), ephemeral=True)


class InventoryView(Page):
    def __init__(self, user: discord.abc.User):
        super().__init__(user=user, timeout=None)

    def render(self):
        # 取得當前頁面的物品列表
        rows, page, total_pages = get_page(self.page, self.user.id)

        # 存入物件狀態
        self.page = page
        self.total_pages = total_pages

        # 建立容器
        container = ui.Container(accent_color=0)
        container.add_item(ui.TextDisplay(content=f"## 🪎 背包"))
        container.add_item(ui.Separator())

        # 印出物品列表
        if not rows:
            container.add_item(ui.TextDisplay(content="> *沒有任何可以顯示的物品。*"))
        else:
            for row in rows:
                line = summary_line(row.item_id, row.quantity)
                container.add_item(ui.Section(line, accessory=ItemButton(row)))

        container.add_item(self.page_action(self.total_pages))

        # 清除舊元件，加入更新後的元件
        self.clear_items()
        self.add_item(container)


class ItemButton(ui.Button):
    def __init__(self, record: ItemStack):
        self.record = record

        super().__init__(
            label="選擇",
            style=discord.ButtonStyle.secondary,
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=ItemView(interaction.user, self.record))


async def setup(bot: commands.Bot):
    await bot.add_cog(InventoryCog(bot))
