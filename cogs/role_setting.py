from discord.ext import commands

from ui.views import RoleSettingView


# ----------------------------------------------------------------
# 圖案身分組
# ----------------------------------------------------------------

FFXIV_TITLE = "<:ffxiv_mentor:1484220305617715300> 最終幻想身分組（圖案）"
FFXIV_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574496239456882840/ffxiv_evercold.png"
FFXIV_TAG   = "final_fantasy"


class FFXIVRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="ffxiv_role_setting")
    @commands.is_owner()
    async def ffxiv_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=FFXIV_TITLE, media=FFXIV_MEDIA, tag=FFXIV_TAG))


MINECRAFT_TITLE = "<:minecraft_pufferfish:1484222619439071363> 麥塊身分組（圖案）"
MINECRAFT_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574574777333457027/minecraft_sift_1.png"
MINECRAFT_TAG   = "minecraft"


class MinecraftRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="minecraft_role_setting")
    @commands.is_owner()
    async def minecraft_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=MINECRAFT_TITLE, media=MINECRAFT_MEDIA, tag=MINECRAFT_TAG))


PIKMIN_TITLE = "<:ice_pikmin:1532621199450837002> 皮克敏身分組（圖案）"
PIKMIN_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574712678499229717/pikmin_bloom_1.png"
PIKMIN_TAG   = "pikmin"


class PikminRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="pikmin_role_setting")
    @commands.is_owner()
    async def pikmin_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=PIKMIN_TITLE, media=PIKMIN_MEDIA, tag=PIKMIN_TAG))


AFTERNOON_TEA_TITLE = "<:berry_pie:1484226514336612472> 下午茶身分組（圖案）"
AFTERNOON_TEA_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574822279454654544/tea.png"
AFTERNOON_TEA_TAG   = "afternoon_tea"


class AfternoonTeaRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="afternoon_tea_role_setting")
    @commands.is_owner()
    async def afternoon_tea_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=AFTERNOON_TEA_TITLE, media=AFTERNOON_TEA_MEDIA, tag=AFTERNOON_TEA_TAG))


PLURK_TITLE = "<:fox_1_baby_1:1267438830546583585> 噗浪身分組（圖案）"
PLURK_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574580192540889149/plurk_1.png"
PLURK_TAG   = "plurk"


class PlurkRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="plurk_role_setting")
    @commands.is_owner()
    async def plurk_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=PLURK_TITLE, media=PLURK_MEDIA, tag=PLURK_TAG))


# ----------------------------------------------------------------
# 顏色身分組
# ----------------------------------------------------------------

GRADIENT_TITLE = "<:prism:1508384924628025374> 漸層身分組（顏色）"
GRADIENT_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574517682240487546/gradient_2.jpg"
GRADIENT_TAG   = "gradient"


class GradientRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="gradient_role_setting")
    @commands.is_owner()
    async def gradient_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=GRADIENT_TITLE, media=GRADIENT_MEDIA, tag=GRADIENT_TAG))


FLOWER_TITLE = "<:rudbeckia:1467093280071094333> 花朵身分組（顏色）"
FLOWER_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574727401190068284/flower.png"
FLOWER_TAG   = "flower"


class FlowerRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="flower_role_setting")
    @commands.is_owner()
    async def flower_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=FLOWER_TITLE, media=FLOWER_MEDIA, tag=FLOWER_TAG))


FOOD_TITLE = "<:watermelon:1539354918098444328> 食物身分組（顏色）"
FOOD_MEDIA = "https://cdn.discordapp.com/attachments/1491046495812718672/1574781002600030319/fruit.png"
FOOD_TAG   = "food"


class FoodRoleSettingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="food_role_setting")
    @commands.is_owner()
    async def food_role_setting(self, ctx: commands.Context):
        await ctx.send(view=RoleSettingView(title=FOOD_TITLE, media=FOOD_MEDIA, tag=FOOD_TAG))


async def setup(bot: commands.Bot):
    # 圖案身分組
    await bot.add_cog(FFXIVRoleSettingCog(bot))
    await bot.add_cog(MinecraftRoleSettingCog(bot))
    await bot.add_cog(PikminRoleSettingCog(bot))
    await bot.add_cog(AfternoonTeaRoleSettingCog(bot))
    await bot.add_cog(PlurkRoleSettingCog(bot))

    # 顏色身分組
    await bot.add_cog(GradientRoleSettingCog(bot))
    await bot.add_cog(FlowerRoleSettingCog(bot))
    await bot.add_cog(FoodRoleSettingCog(bot))

    # 持久化面板
    bot.add_view(RoleSettingView(title=FFXIV_TITLE,         media=FFXIV_MEDIA,         tag=FFXIV_TAG))
    bot.add_view(RoleSettingView(title=MINECRAFT_TITLE,     media=MINECRAFT_MEDIA,     tag=MINECRAFT_TAG))
    bot.add_view(RoleSettingView(title=PIKMIN_TITLE,        media=PIKMIN_MEDIA,        tag=PIKMIN_TAG))
    bot.add_view(RoleSettingView(title=AFTERNOON_TEA_TITLE, media=AFTERNOON_TEA_MEDIA, tag=AFTERNOON_TEA_TAG))
    bot.add_view(RoleSettingView(title=PLURK_TITLE,         media=PLURK_MEDIA,         tag=PLURK_TAG))
    bot.add_view(RoleSettingView(title=GRADIENT_TITLE,      media=GRADIENT_MEDIA,      tag=GRADIENT_TAG))
    bot.add_view(RoleSettingView(title=FLOWER_TITLE,        media=FLOWER_MEDIA,        tag=FLOWER_TAG))
    bot.add_view(RoleSettingView(title=FOOD_TITLE,          media=FOOD_MEDIA,          tag=FOOD_TAG))
