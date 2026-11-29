from dataclasses import dataclass

from typing import Callable

from data.schema import Choice

@dataclass
class Action:
    text: str

@dataclass
class ActionContext:
    player_id: int
    choice   : Choice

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
    return Action(text="你試圖釣魚，但沒有釣到任何東西。")