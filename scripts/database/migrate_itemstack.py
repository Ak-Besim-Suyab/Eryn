"""
將既有的 inventory 與 iteminstance 資料表合併遷移為 itemstack，
並同步更新 itemaffix 的外鍵指向 itemstack(id)，完整保留既有玩家物品資料。
"""
import shutil
import sqlite3
from pathlib import Path

from config import DATABASE_PATH


def migrate(db_path: Path | str = DATABASE_PATH):
    db_path = Path(db_path)
    if not db_path.exists():
        print(f"找不到資料庫檔案：{db_path}")
        return

    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        tables = {
            row[0]
            for row in cur.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        }

        has_old = "inventory" in tables or "iteminstance" in tables
        if "itemstack" in tables and not has_old:
            print("itemstack 資料表已完成遷移，略過。")
            return

        if not has_old:
            print("inventory 與 iteminstance 資料表均不存在，啟動機器人時會自動建立 itemstack 資料表。")
            return

        if "itemstack" in tables and has_old:
            print("同時存在 itemstack 與舊資料表，請先手動確認資料後再執行遷移。")
            return

        backup_path = db_path.with_suffix(db_path.suffix + ".bak")
        shutil.copy2(db_path, backup_path)
        print(f"已備份原資料庫至：{backup_path}")

        old_inv_count = cur.execute('SELECT COUNT(*) FROM "inventory"').fetchone()[0] if "inventory" in tables else 0
        old_inst_count = cur.execute('SELECT COUNT(*) FROM "iteminstance"').fetchone()[0] if "iteminstance" in tables else 0
        old_affix_count = cur.execute('SELECT COUNT(*) FROM "itemaffix"').fetchone()[0] if "itemaffix" in tables else 0

        cur.execute("PRAGMA foreign_keys = OFF")
        with conn:
            cur.execute("""
                CREATE TABLE "itemstack" (
                    "id" INTEGER NOT NULL PRIMARY KEY,
                    "player_id" INTEGER NOT NULL,
                    "item_id" TEXT NOT NULL,
                    "quantity" INTEGER NOT NULL DEFAULT 1,
                    "slot" TEXT,
                    FOREIGN KEY ("player_id") REFERENCES "player" ("id") ON DELETE CASCADE
                )
            """)

            # 先搬移 iteminstance 並保留 id，確保 itemaffix 外鍵對應一致
            if "iteminstance" in tables:
                cur.execute("""
                    INSERT INTO "itemstack" ("id", "player_id", "item_id", "quantity", "slot")
                    SELECT "id", "player_id", "item_id", 1, "slot"
                    FROM "iteminstance"
                """)

            # 搬移 inventory 的堆疊物品資料
            if "inventory" in tables:
                cur.execute("""
                    INSERT INTO "itemstack" ("player_id", "item_id", "quantity", "slot")
                    SELECT "player_id", "item_id", COALESCE("quantity", 0), NULL
                    FROM "inventory"
                """)

            # 重建 itemaffix 使其外鍵指向 itemstack(id)
            if "itemaffix" in tables:
                cur.execute("""
                    CREATE TABLE "itemaffix_new" (
                        "id" INTEGER NOT NULL PRIMARY KEY,
                        "item_id" INTEGER NOT NULL,
                        "scope" TEXT NOT NULL,
                        "stat" TEXT NOT NULL,
                        "operator" TEXT NOT NULL,
                        "value" INTEGER NOT NULL,
                        FOREIGN KEY ("item_id") REFERENCES "itemstack" ("id") ON DELETE CASCADE
                    )
                """)
                cur.execute("""
                    INSERT INTO "itemaffix_new" ("id", "item_id", "scope", "stat", "operator", "value")
                    SELECT "id", "item_id", "scope", "stat", "operator", "value"
                    FROM "itemaffix"
                """)
                cur.execute('DROP TABLE "itemaffix"')
                cur.execute('ALTER TABLE "itemaffix_new" RENAME TO "itemaffix"')
                cur.execute('CREATE INDEX "itemaffix_item_id" ON "itemaffix" ("item_id")')

            if "inventory" in tables:
                cur.execute('DROP TABLE "inventory"')
            if "iteminstance" in tables:
                cur.execute('DROP TABLE "iteminstance"')

            cur.execute('CREATE INDEX "itemstack_player_id" ON "itemstack" ("player_id")')
            cur.execute('CREATE INDEX "itemstack_player_id_item_id" ON "itemstack" ("player_id", "item_id")')
            cur.execute('CREATE UNIQUE INDEX "itemstack_player_id_slot" ON "itemstack" ("player_id", "slot")')

        cur.execute("PRAGMA foreign_keys = ON")

        new_count = cur.execute('SELECT COUNT(*) FROM "itemstack"').fetchone()[0]
        new_affix_count = cur.execute('SELECT COUNT(*) FROM "itemaffix"').fetchone()[0] if "itemaffix" in tables else 0
        expected = old_inv_count + old_inst_count
        if new_count != expected:
            raise RuntimeError(f"遷移筆數不符：預期 {expected}，實際 {new_count}")

        print(f"遷移完成！itemstack 共保留 {new_count} / {expected} 筆（inventory={old_inv_count}、iteminstance={old_inst_count}），itemaffix 保留 {new_affix_count} / {old_affix_count} 筆。")
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
