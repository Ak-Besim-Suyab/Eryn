"""
將 player 資料表的 race 欄位同步為允許 NULL 且預設為 NULL，
並將所有玩家的 race 欄位重置為 None (SQL NULL)。
"""
import sqlite3
from pathlib import Path

from config import DATABASE_PATH


def _build_column_def(col: tuple) -> str:
    """依 PRAGMA table_info 結果組合欄位定義，僅將 race 調整為可 NULL 且無預設值"""
    _, name, col_type, notnull, dflt_value, pk = col

    if name == "race":
        return '"race" TEXT'

    parts = [f'"{name}"']
    if col_type:
        parts.append(col_type)
    if notnull:
        parts.append("NOT NULL")
    if dflt_value is not None:
        parts.append(f"DEFAULT {dflt_value}")
    if pk:
        parts.append("PRIMARY KEY")
    return " ".join(parts)


def migrate(db_path: Path | str = DATABASE_PATH):
    db_path = Path(db_path)
    if not db_path.exists():
        print(f"找不到資料庫檔案：{db_path}")
        return

    # isolation_level=None 以便手動控制 BEGIN IMMEDIATE 交易，避免與執行中的機器人衝突
    conn = sqlite3.connect(db_path, timeout=30, isolation_level=None)
    try:
        cur = conn.cursor()
        cols = cur.execute('PRAGMA table_info("player")').fetchall()
        if not cols:
            print("player 資料表不存在，啟動機器人時會自動以新結構建立。")
            return

        race_col = next((col for col in cols if col[1] == "race"), None)
        if race_col is None:
            print("player 資料表缺少 race 欄位，請手動確認資料表結構。")
            return

        # 檢查 race 欄位是否仍為 NOT NULL 或具有預設值
        need_rebuild  = bool(race_col[3]) or (race_col[4] is not None)
        has_int_pk    = any(col[5] == 1 and col[2].upper() == "INTEGER" for col in cols)

        # PRAGMA foreign_keys 必須在交易外設定，避免 DROP TABLE 觸發級聯刪除
        cur.execute("PRAGMA foreign_keys = OFF")
        cur.execute("BEGIN IMMEDIATE")
        try:
            old_count = cur.execute('SELECT COUNT(*) FROM "player"').fetchone()[0]

            if need_rebuild:
                # 保存既有自訂索引（若有），重建後還原
                index_sqls = [
                    row[0]
                    for row in cur.execute(
                        "SELECT sql FROM sqlite_master WHERE type = 'index' AND tbl_name = 'player' AND sql IS NOT NULL"
                    ).fetchall()
                ]

                col_defs  = ",\n    ".join(_build_column_def(col) for col in cols)
                col_names = ", ".join(f'"{col[1]}"' for col in cols)
                copy_cols = col_names if has_int_pk else f'"rowid", {col_names}'

                cur.execute(f'CREATE TABLE "player_new" (\n    {col_defs}\n)')
                cur.execute(
                    f'INSERT INTO "player_new" ({copy_cols}) '
                    f'SELECT {copy_cols} FROM "player"'
                )
                cur.execute('DROP TABLE "player"')
                cur.execute('ALTER TABLE "player_new" RENAME TO "player"')

                for sql in index_sqls:
                    cur.execute(sql)

                new_count = cur.execute('SELECT COUNT(*) FROM "player"').fetchone()[0]
                if new_count != old_count:
                    raise RuntimeError(f"資料筆數不符：預期 {old_count}，實際 {new_count}")

            # 重置所有玩家的 race 欄位為 NULL
            cur.execute('UPDATE "player" SET "race" = NULL WHERE "race" IS NOT NULL')
            reset_count = cur.rowcount

            cur.execute("COMMIT")
        except Exception:
            if conn.in_transaction:
                cur.execute("ROLLBACK")
            raise
        finally:
            cur.execute("PRAGMA foreign_keys = ON")

        if need_rebuild:
            print(f"已同步 player.race 欄位結構（允許 NULL、預設為 NULL），共保留 {old_count} 筆玩家資料。")
        else:
            print("player.race 欄位結構已為允許 NULL 且預設為 NULL，略過重建資料表。")

        print(f"已重置 {reset_count} 筆玩家的 race 欄位為 None。")
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
