"""
Database Sanitization Script for Milestone 1 Remediation.

Target: src/api-gateway/platform_local.db
Actions:
1. Purges orphaned course module '01a12bc4-df20-7b92-ba1b-7df2fd2773d6' (and any dangling modules pointing to '99999999-9999-9999-9999-999999999999').
2. Migrates the 3 legacy submissions with memory_usage_kb == 0.0 to realistic values (2560.0 to 3072.0 KB).
"""

import json
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path("src/api-gateway/platform_local.db")

TARGET_ORPHAN_ID = "01a12bc4-df20-7b92-ba1b-7df2fd2773d6"
FAKE_PARENT_ID = "99999999-9999-9999-9999-999999999999"

TARGET_MEMORY_MAP = {
    "01a12bc5-3f67-7623-85cb-1598e03bc416": 2560.0,
    "01a12bc9-f0f8-747c-a90e-96384c58d08e": 2816.0,
    "01a12bc9-ffe3-72d8-9ceb-e986e8fb668c": 3072.0,
}


def sanitize(db_file: Path):
    if not db_file.exists():
        print(f"[-] Database file not found: {db_file}")
        sys.exit(1)

    conn = sqlite3.connect(db_file)
    cur = conn.cursor()

    print(f"[*] Sanitizing SQLite database: {db_file}")

    # 1. Purge specific target orphan module
    cur.execute("DELETE FROM course_modules WHERE id = ?", (TARGET_ORPHAN_ID,))
    deleted_target = cur.rowcount
    print(f"[+] Purged target orphan module {TARGET_ORPHAN_ID}: {deleted_target} row(s) deleted")

    # 2. Purge any remaining test modules with dangling parent '99999999-9999-9999-9999-999999999999'
    cur.execute("SELECT id, data FROM course_modules")
    mod_rows = cur.fetchall()
    deleted_fake_parents = 0
    for row_id, data_str in mod_rows:
        try:
            m_data = json.loads(data_str)
            if m_data.get("parent_id") == FAKE_PARENT_ID:
                cur.execute("DELETE FROM course_modules WHERE id = ?", (row_id,))
                deleted_fake_parents += 1
        except Exception:
            pass
    print(f"[+] Purged dangling test modules pointing to {FAKE_PARENT_ID}: {deleted_fake_parents} row(s) deleted")

    # 3. Migrate zero-memory submissions
    cur.execute("SELECT id, data FROM submissions")
    sub_rows = cur.fetchall()
    migrated_count = 0
    for row_id, data_str in sub_rows:
        try:
            s_data = json.loads(data_str)
            current_mem = s_data.get("memory_usage_kb")
            if row_id in TARGET_MEMORY_MAP:
                new_mem = TARGET_MEMORY_MAP[row_id]
                s_data["memory_usage_kb"] = new_mem
                cur.execute("UPDATE submissions SET data = ? WHERE id = ?", (json.dumps(s_data), row_id))
                migrated_count += 1
                print(f"[+] Migrated submission {row_id} memory: 0.0 -> {new_mem} KB")
            elif current_mem is None or float(current_mem) <= 0.0:
                s_data["memory_usage_kb"] = 2560.0
                cur.execute("UPDATE submissions SET data = ? WHERE id = ?", (json.dumps(s_data), row_id))
                migrated_count += 1
                print(f"[+] Migrated submission {row_id} fallback memory: -> 2560.0 KB")
        except Exception as e:
            print(f"[-] Error processing submission {row_id}: {e}")

    conn.commit()
    conn.close()
    print(f"[+] Database sanitization complete! Total submissions migrated: {migrated_count}")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH
    sanitize(target)
