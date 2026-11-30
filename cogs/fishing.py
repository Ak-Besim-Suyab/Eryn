import discord
from discord import app_commands
from discord.ext import commands

from lib.util import dice
from ui.view.fishing import FishingResultView


class FishingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="釣魚", description="於所在地點釣魚")
    async def fishing(self, interaction: discord.Interaction):
        result = dice.roll(20)
        await interaction.response.send_message(view=FishingResultView(interaction, result))


async def setup(bot: commands.Bot):
    await bot.add_cog(FishingCog(bot))
