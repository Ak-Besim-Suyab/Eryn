"""
意圖判斷測試腳本，用同一組 prompt 與句子比較不同模型的準確率與耗時
"""
import asyncio
import json

import aiohttp

URL = "http://localhost:11434/api/chat"

# 模型名稱 : think 參數 (None 代表不傳, 不支援思考模式的模型傳了可能會報錯)
MODELS = {
    "qwen2.5:7b": None,
    "qwen3.5:4b": False,
}

SYSTEM_PROMPT = """你是 TRPG 的意圖判斷器。判斷玩家訊息屬於哪一類，只回傳 JSON，不要解釋：
- "fish"：玩家明確表示要做出釣魚的動作（例如：釣魚、甩竿、我要抓魚）
- "ask"：玩家只是在詢問或打聽（例如：這裡有魚嗎、哪裡可以釣魚）
- "none"：與釣魚無關
若提到數量，填入 quantity。"""

SCHEMA = {
    "type": "object",
    "properties": {
        "intent"   : {"type": "string", "enum": ["fish", "ask", "none"]},
        "quantity" : {"type": "integer"},
    },
    "required": ["intent"],
}

# (句子, 預期意圖, 預期數量或 None 代表不檢查)
CASES = [
    ("釣魚",                     "fish", None),
    ("我想釣魚",                 "fish", None),
    ("甩個竿看看",               "fish", None),
    ("來去河邊坐坐，釣個魚",     "fish", None),
    ("我他媽的要抓一百條魚",     "fish", 100),
    ("我要釣 5 條魚",            "fish", 5),
    ("先釣一下魚好了",           "fish", None),
    ("這裡有魚嗎？",             "ask",  None),
    ("哪裡可以釣魚",             "ask",  None),
    ("水裡有什麼東西嗎",         "ask",  None),
    ("這條河看起來能釣魚嗎",     "ask",  None),
    ("我不想釣魚",               "none", None),
    ("先不釣了",                 "none", None),
    ("我才不要釣魚咧",           "none", None),
    ("收集石頭",                 "none", None),
    ("我想睡覺",                 "none", None),
    ("今天天氣真好",             "none", None),
    ("我晚餐吃了烤魚",           "none", None),
    ("這條魚好大",               "none", None),
    ("哈哈哈哈",                 "none", None),
]

async def ask(session: aiohttp.ClientSession, model: str, think: bool | None, text: str) -> tuple[dict | None, float]:
    """
    呼叫模型並返回 (解析後的 JSON, 耗時秒數)，失敗時 JSON 為 None
    """
    payload = {
        "model"     : model,
        "stream"    : False,
        "format"    : SCHEMA,
        "keep_alive": "5m",
        "options"   : {"num_ctx": 2048, "num_predict": 40, "temperature": 0},
        "messages"  : [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": text},
        ],
    }
    if think is not None:
        payload["think"] = think

    try:
        async with session.post(URL, json=payload, timeout=aiohttp.ClientTimeout(total=60)) as resp:
            data = await resp.json()

        if "message" not in data:
            print(f"  ⚠️ API 錯誤: {data.get('error', data)}")
            return None, 0.0

        seconds = data["total_duration"] / 1e9  # 奈秒轉秒
        return json.loads(data["message"]["content"]), seconds

    except Exception as e:
        print(f"  ⚠️ 呼叫失敗: {e}")
        return None, 0.0

async def run(model: str, think: bool | None) -> dict:
    print(f"\n===== {model} =====")

    correct = 0
    times   = []
    wrongs  = []

    async with aiohttp.ClientSession() as session:

        # 暖機：先載入模型，避免第一筆的載入時間污染耗時統計
        await ask(session, model, think, "你好")

        for text, expect_intent, expect_quantity in CASES:
            result, seconds = await ask(session, model, think, text)

            got_intent   = result.get("intent")   if result else None
            got_quantity = result.get("quantity") if result else None

            ok = got_intent == expect_intent
            if ok and expect_quantity is not None:
                ok = got_quantity == expect_quantity

            if ok:
                correct += 1
            else:
                wrongs.append((text, expect_intent, got_intent, got_quantity))

            times.append(seconds)
            mark = "✅" if ok else "❌"
            print(f"{mark} {seconds:4.1f}s | 預期 {expect_intent:4} | 實際 {str(got_intent):4} | 數量 {got_quantity} | {text}")

    return {"model": model, "correct": correct, "times": times, "wrongs": wrongs}

async def main():
    reports = []
    for model, think in MODELS.items():
        reports.append(await run(model, think))

    print("\n===== 總結 =====")
    for r in reports:
        total = len(CASES)
        avg   = sum(r["times"]) / len(r["times"])
        print(f"{r['model']:12} 準確率 {r['correct']}/{total} ({r['correct'] / total:.0%}) | 平均 {avg:.1f}s | 最慢 {max(r['times']):.1f}s")

asyncio.run(main())