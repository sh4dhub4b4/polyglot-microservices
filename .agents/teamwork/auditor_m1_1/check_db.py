import sqlite3
import json

conn = sqlite3.connect('src/api-gateway/platform_local.db')
cursor = conn.cursor()
tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print(f"Total tables: {len(tables)}")
for t in sorted(tables):
    count = cursor.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    print(f"  {t}: {count}")

# Check CTF challenges
print("\n--- CTF Challenges ---")
for row in cursor.execute("SELECT id, data FROM ctf_challenges").fetchall():
    d = json.loads(row[1])
    print(f"  {row[0]} | cat={d.get('category')} | pts={d.get('points')} | flag={d.get('flag')} | solved={d.get('is_solved')}")

# Check Scoreboard
print("\n--- Scoreboard ---")
for row in cursor.execute("SELECT id, data FROM scoreboard").fetchall():
    d = json.loads(row[1])
    print(f"  rank={d.get('rank')} | team={d.get('team')} | pts={d.get('points')} | shift={d.get('rank_shift')}")

# Check Submissions
print("\n--- Submissions ---")
for row in cursor.execute("SELECT id, data FROM submissions").fetchall():
    d = json.loads(row[1])
    print(f"  {row[0]} | time={d.get('execution_time_ms')}ms | mem={d.get('memory_usage_kb')}KB | exit={d.get('exit_code')}")

# Check Course Modules
print("\n--- Course Modules Hierarchy sample ---")
for row in cursor.execute("SELECT id, data FROM course_modules LIMIT 10").fetchall():
    d = json.loads(row[1])
    print(f"  {row[0]} | type={d.get('content_type')} | parent={d.get('parent_id')} | title={d.get('title')}")
