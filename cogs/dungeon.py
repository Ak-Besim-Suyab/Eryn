import discord
from discord import app_commands, ui
from discord.ext import commands

from lib import player
from models import Player
from ui.view import JobSettingView, NoticeView, RaceSettingView


class DungeonCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="dungeon", description="建立並開始地下城冒險")
    async def dungeon(self, interaction: discord.Interaction):
        p = player.get(interaction.user.id)

        if p.race is None or p.job is None:
            await interaction.response.send_message(view=CharacterCheckView(p), ephemeral=True)
            return

        await interaction.response.send_message(view=NoticeView("地城系統尚未完成"))


class CharacterCheckView(ui.LayoutView):
    """檢查角色卡必填欄位是否齊全的引導視圖"""

    def __init__(self, p: Player):
        super().__init__(timeout=None)

        container = ui.Container()
        container.add_item(ui.TextDisplay("您似乎還沒有將角色卡填寫完整，開始冒險前請先寫好角色卡喔！"))
        container.add_item(ui.Separator())

        if p.race is None:
            race_btn = ui.Button(label="填寫", style=discord.ButtonStyle.secondary)
            race_btn.callback = self.on_fill_race
            container.add_item(ui.Section("未填寫的欄位：種族", accessory=race_btn))

        if p.job is None:
            job_btn = ui.Button(label="填寫", style=discord.ButtonStyle.secondary)
            job_btn.callback = self.on_fill_job
            container.add_item(ui.Section("未填寫的欄位：職業", accessory=job_btn))

        self.add_item(container)

    async def on_fill_race(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=RaceSettingView(), ephemeral=True)

    async def on_fill_job(self, interaction: discord.Interaction):
        await interaction.response.send_message(view=JobSettingView(), ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(DungeonCog(bot))
