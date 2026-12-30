import time
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

cid = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
PUBLIC_DIR = Path('src/frontend-web/public/qa-screenshots')
ARTIFACT_DIR = Path(r'C:\Users\adnan\.gemini\antigravity\brain\dd90c4dd-1d7b-450e-98a2-2a3013d6f32d')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    
    # Login as faculty
    page.goto('http://127.0.0.1:8000/login')
    page.fill('input[type="email"]', 'faculty@polyglot.edu')
    page.fill('input[type="password"]', 'Faculty123!')
    page.click('button[type="submit"]')
    page.wait_for_load_state('networkidle')
    time.sleep(1.0)
    
    # 1. Course Stream
    page.goto(f'http://127.0.0.1:8000/teacher/courses/{cid}')
    page.wait_for_load_state('networkidle')
    time.sleep(1.2)
    p_stream = PUBLIC_DIR / '04_faculty_course_stream.png'
    page.screenshot(path=str(p_stream))
    if ARTIFACT_DIR.exists():
        shutil.copy2(p_stream, ARTIFACT_DIR / '04_faculty_course_stream.png')
    print('Captured faculty stream!')

    # 2. Gradebook
    page.goto(f'http://127.0.0.1:8000/teacher/courses/{cid}/gradebook')
    page.wait_for_load_state('networkidle')
    time.sleep(1.5)
    p_gb = PUBLIC_DIR / '05_faculty_gradebook_autograder.png'
    page.screenshot(path=str(p_gb))
    if ARTIFACT_DIR.exists():
        shutil.copy2(p_gb, ARTIFACT_DIR / '05_faculty_gradebook_autograder.png')
    print('Captured faculty gradebook!')

    # 3. Module Hierarchy
    page.goto(f'http://127.0.0.1:8000/teacher/courses/{cid}/modules')
    page.wait_for_load_state('networkidle')
    time.sleep(1.2)
    p_mod = PUBLIC_DIR / '06_faculty_module_hierarchy.png'
    page.screenshot(path=str(p_mod))
    if ARTIFACT_DIR.exists():
        shutil.copy2(p_mod, ARTIFACT_DIR / '06_faculty_module_hierarchy.png')
    print('Captured faculty module hierarchy!')

    browser.close()
