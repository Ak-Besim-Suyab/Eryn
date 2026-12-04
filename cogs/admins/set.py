"""
此元件用於提供機器人擁有者直接設定或清空玩家資料的管理指令。
"""
import discord
from discord.ext import commands

from lib import player


class SetCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    @commands.is_owner()
    async def set(self, ctx: commands.Context):
        await ctx.send("用法：`!set <param> <member> <value>`")

    @set.command()
    @commands.is_owner()
    async def job(self, ctx: commands.Context, member: discord.Member, job_id: str):
        success = player.set_job(member.id, job_id)
        if not success:
            await ctx.send(f"❌ 設定 {member.display_name} 的職業為 `{job_id}` 失敗，請確認職業 ID 是否正確")
            return

        await ctx.send(f"✅ 已將 {member.display_name} 的職業設定為 `{job_id}`")

    @set.command()
    @commands.is_owner()
    async def race(self, ctx: commands.Context, member: discord.Member, race_id: str):
        success = player.set_race(member.id, race_id)
        if not success:
            await ctx.send(f"❌ 設定 {member.display_name} 的種族為 `{race_id}` 失敗，請確認種族 ID 是否正確")
            return

        await ctx.send(f"✅ 已將 {member.display_name} 的種族設定為 `{race_id}`")


class ClearCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.group(invoke_without_command=True)
    @commands.is_owner()
    async def clear(self, ctx: commands.Context):
        await ctx.send("用法：`!clear <param> <member>`")

    @clear.command()
    @commands.is_owner()
    async def job(self, ctx: commands.Context, member: discord.Member):
        success = player.set_job(member.id, None)
        if not success:
            await ctx.send(f"❌ 清空 {member.display_name} 的職業失敗")
            return

        await ctx.send(f"✅ 已清空 {member.display_name} 的職業")

    @clear.command()
    @commands.is_owner()
    async def race(self, ctx: commands.Context, member: discord.Member):
        success = player.set_race(member.id, None)
        if not success:
            await ctx.send(f"❌ 清空 {member.display_name} 的種族失敗")
            return

        await ctx.send(f"✅ 已清空 {member.display_name} 的種族")


async def setup(bot: commands.Bot):
    await bot.add_cog(SetCog(bot))
    await bot.add_cog(ClearCog(bot))
