"""
合併 player 資料表中 id 相同的重複資料，
並重建資料表為 id 加上 INTEGER NOT NULL PRIMARY KEY 約束，避免未來再次產生重複列。
"""
import sqlite3
from pathlib import Path

from config import DATABASE_PATH

# 除 id 外，需要檢查是否出現非 NULL 衝突的欄位
CHECK_COLUMNS = (
    "display_name",
    "race",
    "level",
    "experience",
    "region",
    "card",
    "use_pet",
    "timestamp_daily",
    "timestamp_voice",
    "turn",
)


def _find_conflicts(cur: sqlite3.Cursor) -> dict[str, list[tuple]]:
    """檢查相同 id 的多筆紀錄是否存在多個互異的非 NULL 欄位值"""
    conflicts = {}
    for col in CHECK_COLUMNS:
        rows = cur.execute(f"""
            SELECT "id", MIN("{col}"), MAX("{col}")
            FROM "player"
            WHERE "id" IS NOT NULL AND "{col}" IS NOT NULL
            GROUP BY "id"
            HAVING COUNT(DISTINCT "{col}") > 1
        """).fetchall()
        if rows:
            conflicts[col] = rows
    return conflicts


def migrate(db_path: Path | str = DATABASE_PATH, backup_path: Path | str | None = None):
    db_path = Path(db_path)
    if not db_path.exists():
        print(f"找不到資料庫檔案：{db_path}")
        return

    # 如有指定備份路徑，先以 SQLite online backup API 建立一致備份
    if backup_path is not None:
        backup_path = Path(backup_path)
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path, timeout=30) as src:
            with sqlite3.connect(backup_path) as dst:
                src.backup(dst)
        print(f"已備份資料庫至：{backup_path}")

    # isolation_level=None 以便手動控制 BEGIN IMMEDIATE 交易，避免與執行中的機器人衝突
    conn = sqlite3.connect(db_path, timeout=30, isolation_level=None)
    try:
        cur = conn.cursor()
        cols = cur.execute('PRAGMA table_info("player")').fetchall()
        if not cols:
            print("player 資料表不存在，略過。")
            return

        id_col    = next((col for col in cols if col[1] == "id"), None)
        has_pk    = bool(id_col and id_col[5] == 1 and id_col[2].upper() == "INTEGER")
        dup_count = cur.execute("""
            SELECT COUNT(*) FROM (
                SELECT "id" FROM "player" GROUP BY "id" HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        if dup_count == 0 and has_pk:
            print("player 資料表已無重複資料且 id 已設為主鍵，略過。")
            return

        # PRAGMA foreign_keys 必須在交易外設定，避免 DROP TABLE 觸發級聯刪除
        cur.execute("PRAGMA foreign_keys = OFF")
        cur.execute("BEGIN IMMEDIATE")
        try:
            null_id_count = cur.execute(
                'SELECT COUNT(*) FROM "player" WHERE "id" IS NULL'
            ).fetchone()[0]
            if null_id_count > 0:
                raise RuntimeError(f"發現 {null_id_count} 筆 id 為 NULL 的異常資料，請先手動處理。")

            conflicts = _find_conflicts(cur)
            if conflicts:
                detail = "; ".join(f"{col}: {len(rows)} 筆" for col, rows in conflicts.items())
                raise RuntimeError(f"發現相同 id 但非 NULL 欄位值不一致的衝突（{detail}），已中止合併。")

            before_rows   = cur.execute('SELECT COUNT(*) FROM "player"').fetchone()[0]
            distinct_ids  = cur.execute('SELECT COUNT(DISTINCT "id") FROM "player"').fetchone()[0]

            # 保存既有自訂索引（若有），重建後還原
            index_sqls = [
                row[0]
                for row in cur.execute(
                    "SELECT sql FROM sqlite_master WHERE type = 'index' AND tbl_name = 'player' AND sql IS NOT NULL"
                ).fetchall()
            ]

            # 依 models/player.py 定義重建資料表並加上 PRIMARY KEY，防止日後再產生重複列
            cur.execute("""
                CREATE TABLE "player_new" (
                    "id"              INTEGER NOT NULL PRIMARY KEY,
                    "display_name"    TEXT NOT NULL DEFAULT '無名的旅人',
                    "race"            TEXT,
                    "level"           INTEGER NOT NULL DEFAULT 1,
                    "experience"      REAL NOT NULL DEFAULT 0.0,
                    "region"          TEXT NOT NULL DEFAULT 'port_norse',
                    "card"            TEXT,
                    "use_pet"         INTEGER NOT NULL DEFAULT 0,
                    "timestamp_daily" REAL,
                    "timestamp_voice" REAL,
                    "turn"            INTEGER NOT NULL DEFAULT 0
                )
            """)

            # 依 id 分組合併所有非 NULL 欄位值，並以模型預設值補齊必要欄位
            cur.execute("""
                INSERT INTO "player_new" (
                    "id",
                    "display_name",
                    "race",
                    "level",
                    "experience",
                    "region",
                    "card",
                    "use_pet",
                    "timestamp_daily",
                    "timestamp_voice",
                    "turn"
                )
                SELECT
                    "id",
                    COALESCE(
                        MAX(CASE WHEN "display_name" != '無名的旅人' THEN "display_name" END),
                        MAX("display_name"),
                        '無名的旅人'
                    ),
                    MAX("race"),
                    COALESCE(MAX("level"), 1),
                    COALESCE(MAX("experience"), 0.0),
                    COALESCE(MAX("region"), 'port_norse'),
                    MAX("card"),
                    COALESCE(MAX("use_pet"), 0),
                    MAX("timestamp_daily"),
                    MAX("timestamp_voice"),
                    COALESCE(MAX("turn"), 0)
                FROM "player"
                GROUP BY "id"
            """)

            cur.execute('DROP TABLE "player"')
            cur.execute('ALTER TABLE "player_new" RENAME TO "player"')

            for sql in index_sqls:
                cur.execute(sql)

            after_rows = cur.execute('SELECT COUNT(*) FROM "player"').fetchone()[0]
            if after_rows != distinct_ids:
                raise RuntimeError(f"合併後筆數不符：預期 {distinct_ids}，實際 {after_rows}")

            cur.execute("COMMIT")
        except Exception:
            if conn.in_transaction:
                cur.execute("ROLLBACK")
            raise
        finally:
            cur.execute("PRAGMA foreign_keys = ON")

        removed = before_rows - after_rows
        print(f"合併完成！player 資料表由 {before_rows} 筆整併為 {after_rows} 筆（移除 {removed} 筆重複列），並已補上 id 主鍵約束。")
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
