import discord
from discord import app_commands
from discord.ext import commands
from discord import ui

from models import Player

class DungeonCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @app_commands.command(name="dungeon", description="建立並開始地下城冒險")
    async def dungeon(self, interaction: discord.Interaction):

        # TODO: 實作玩家入口，檢查玩家是否已填寫完角色卡，沒有的話提醒玩家先填寫
        player, _ = Player.get_or_create(id=interaction.user.id)

        if player.race is None:

            container = ui.Container()

            container.add_item(ui.TextDisplay("您似乎還沒有將角色卡填寫完整，開始冒險前請先寫好角色卡喔！"))
            container.add_item(ui.Separator())
            container.add_item(ui.Section("種族\n-# 未填寫", accessory=ui.Button(label="填寫", style=discord.ButtonStyle.secondary)))

            await interaction.response.send_message(view=ui.LayoutView().add_item(container), ephemeral=True)
            return

        await interaction.response.send_message("地城系統尚未完成")

class RaceFillOutView(ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)

        container = ui.Container()
        container.add_item(ui.TextDisplay("請選擇您的種族："))

        self.add_item(container)

async def setup(bot: commands.Bot):
    await bot.add_cog(DungeonCog(bot))
