import time
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

eid = '01a12bcb-2f46-719a-acd6-f7a01111f6ff'
PUBLIC_DIR = Path('src/frontend-web/public/qa-screenshots')
ARTIFACT_DIR = Path(r'C:\Users\adnan\.gemini\antigravity\brain\dd90c4dd-1d7b-450e-98a2-2a3013d6f32d')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 900})
    
    # Login
    page.goto('http://127.0.0.1:8000/login')
    page.fill('input[type="email"]', 'student@polyglot.edu')
    page.fill('input[type="password"]', 'Student123!')
    page.click('button[type="submit"]')
    page.wait_for_load_state('networkidle')
    time.sleep(1.0)
    
    # Navigate to active exam take page
    page.goto(f'http://127.0.0.1:8000/student/exams/{eid}/take')
    page.wait_for_load_state('networkidle')
    time.sleep(1.5)
    
    p1 = PUBLIC_DIR / '09_student_proctored_exam_active.png'
    page.screenshot(path=str(p1))
    if ARTIFACT_DIR.exists():
        shutil.copy2(p1, ARTIFACT_DIR / '09_student_proctored_exam_active.png')
    print('Captured active exam take page!')
    
    # Dispatch blur event to trigger anti-cheat overlay
    page.evaluate("window.dispatchEvent(new Event('blur'))")
    time.sleep(0.5)
    
    p2 = PUBLIC_DIR / '10_student_proctor_strike_alert.png'
    page.screenshot(path=str(p2))
    if ARTIFACT_DIR.exists():
        shutil.copy2(p2, ARTIFACT_DIR / '10_student_proctor_strike_alert.png')
    print('Captured strike alert overlay!')
    browser.close()
