from dataclasses import dataclass
from typing import Callable

import discord

from data.schema import Choice, Region
from lib.util import dice
from ui.view.fishing import FishingResultView

@dataclass
class Action:
    text: str = ""
    view: discord.ui.LayoutView | None = None


@dataclass
class ActionContext:
    """
    執行動作後的上下文，提供給動作處理函式的參數
    """
    interaction : discord.Interaction
    choice      : Choice
    region      : Region | None = None

    @property
    def player(self) -> discord.User:
        return self.interaction.user


ACTIONS: dict[str, Callable[[ActionContext], Action]] = {}


def action(name: str):
    def decorator(func: Callable[[ActionContext], Action]):
        ACTIONS[name] = func
        return func
    return decorator


def resolve(ctx: ActionContext) -> Action:
    handler = ACTIONS.get(ctx.choice.action)
    if handler is None:
        return Action(text="什麼也沒發生。")
    return handler(ctx)

# ----------------------------------------------------------------
# Actions
# ----------------------------------------------------------------

@action("ignore")
def ignore(ctx: ActionContext) -> Action:
    return Action(text="你沒有理會，並離開了這裡。")


@action("dig")
def dig(ctx: ActionContext) -> Action:
    return Action(text="你挖了挖，什麼也沒有。")


@action("investigate")
def investigate(ctx: ActionContext) -> Action:
    return Action(text="你仔細觀察了溪流，發現了一些有趣的東西。")


@action("fish")
def fish(ctx: ActionContext) -> Action:
    result = dice.roll(20, 5)
    region_id = ctx.region.id if ctx.region else None
    return Action(view=FishingResultView(ctx.interaction, result, region_id=region_id))
