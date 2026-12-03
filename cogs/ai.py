import aiohttp

from discord.ext import commands

from cores import logger

URL   = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"

class AICog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    @commands.command(name="elin")
    async def response(self, ctx: commands.Context, *, message: str):

        system = "你是一隻貓，Discord 社群助手，使用極為簡短的語氣進行回應，不使用表情符號，回應語言使用繁體中文，如果有人問九条是不是人之類的問題，請回答不是"

        answer = await chat(message, system=system)
        if answer is None:
            await ctx.send("好像哪裡出錯了，我無法正確回應。")
            return
        
        await ctx.send(answer[:2000])
    
async def chat(prompt: str, system: str = "", timeout: float = 15) -> str | None:
    """
    呼叫本地模型並返回回應文字，失敗或逾時返回 None
    """
    payload = {
        "model"     : MODEL,
        "stream"    : False,
        "think"     : False,
        "keep_alive": "60s",
        "options"   : {"num_ctx": 2048},
        "messages"  : [
            {"role": "system", "content": system},
            {"role": "user",   "content": prompt},
        ],
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(URL, json=payload, timeout=aiohttp.ClientTimeout(total=timeout)) as resp:
                if resp.status != 200:
                    logger.warning(f"AI 呼叫失敗，狀態碼: {resp.status}")
                    return None
                data = await resp.json()
                return data["message"]["content"]
    except Exception as e:
        logger.warning(f"AI 呼叫發生錯誤: {e}")
        return None

async def setup(bot: commands.Bot):
    await bot.add_cog(AICog(bot))