from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar

from .component import ComponentMap, Componentized, create

if TYPE_CHECKING:
    import discord
    from models import ItemStack

@dataclass
class UseContext:
    """物品使用時傳遞給元件的上下文"""
    interaction: "discord.Interaction"
    stack      : "ItemStack"

# -------------------------------------------------------
# 元件的 `label` 為選單顯示的動作名稱 (None 代表沒有可執行動作)，
# `on_use` 回傳 True 代表使用成功，由呼叫端決定是否重新整理畫面。
# 元件內需要使用 lib / ui 時請在方法內延遲匯入，避免循環匯入。
# -------------------------------------------------------

@dataclass(frozen=True)
class Food:
    label: ClassVar[str] = "使用"

    saturation: float = 0.0

    async def on_use(self, ctx: UseContext) -> bool:
        # TODO: 食用效果尚未實作
        return False

@dataclass(frozen=True)
class Affix:
    scope: str
    stat: str
    value: int | float
    operator: str = "add"

@dataclass(frozen=True)
class Equipment:
    label: ClassVar[str] = "裝備"

    slot: str | None = None
    affixes: tuple[Affix, ...] = ()

    async def on_use(self, ctx: UseContext) -> bool:
        """裝備物品至對應欄位"""
        from lib import player
        from ui.view import NoticeView

        success, msg = player.equip(ctx.interaction.user.id, ctx.stack.item_id, self.slot)
        await ctx.interaction.followup.send(view=NoticeView(msg), ephemeral=True)
        return success

@dataclass(frozen=True)
class LootMessage:
    success : str = ""
    failure : str = ""

@dataclass(frozen=True)
class Loot:
    label: ClassVar[str] = "開啟"

    loot_tables : tuple[str, ...] = ()
    difficulty  : int             = 0
    message     : LootMessage     = field(default_factory=LootMessage)

    async def on_use(self, ctx: UseContext) -> bool:
        """開啟物品並發放戰利品"""
        from lib import player, view

        item     = ctx.stack.item
        contents = {
            "display_name": ctx.interaction.user.display_name,
            "item_name"   : item.name,
        }

        success, item_lines = player.open_item(ctx.interaction.user.id, item, 1)
        if not success:
            await ctx.interaction.followup.send(view=view.create("open_fail", **contents))
            return False

        descriptions = ["**獲得物品：**", *item_lines]
        contents["descriptions"] = "\n".join(descriptions)

        await ctx.interaction.followup.send(view=view.create("open_success", **contents))
        return True

# -------------------------------------------------------

FOOD      = create("food",      lambda raw: Food(**raw))
LOOT      = create("loot",      lambda raw: Loot(loot_tables=tuple(raw.get("loot_tables") or []), difficulty=raw.get("difficulty", 0), message=LootMessage(**(raw.get("message") or {}))))
EQUIPMENT = create("equipment", lambda raw: Equipment(slot=raw.get("slot"), affixes=tuple(Affix(**a) for a in (raw.get("affixes") or []))))
AFFIX     = create("affix",     lambda raw: Affix(**raw))

# -------------------------------------------------------

@dataclass
class Item(Componentized):
    id: str
    name: str        = "未知物品"
    description: str = "沒有任何描述"
    tooltip: str     = "無"
    icon: str        = "📦"

    tags: list[str] | None   = field(default_factory=list)
    components: ComponentMap = field(default_factory=lambda: ComponentMap({}))

    def has_tags(self, *tags) -> bool:
        return set(tags).issubset(self.tags)

    def actions(self) -> list[tuple[str, str]]:
        """回傳物品可執行的動作 (顯示名稱, 元件名稱)，僅包含有定義 `label` 的元件"""
        return [
            (comp.label, key.name)
            for key, comp in self.components.items()
            if getattr(comp, "label", None)
        ]
