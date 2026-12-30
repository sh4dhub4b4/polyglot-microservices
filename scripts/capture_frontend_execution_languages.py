import asyncio
from playwright.async_api import async_playwright
import os

BASE_URL = "http://localhost:8000"
OUTPUT_DIR = "src/frontend-web/public/qa-screenshots"
BRAIN_DIR = r"C:\Users\adnan\.gemini\antigravity\brain\dd90c4dd-1d7b-450e-98a2-2a3013d6f32d"

LANGUAGES_TO_TEST = [
    {
        "label": "Python 3.11",
        "value": "python-ds",
        "code": "print('Academic Sandbox: Python Execution Verified [42]')\n",
        "filename": "exec_01_python.png"
    },
    {
        "label": "C++17 (g++ -O2)",
        "value": "cpp-basic",
        "code": "#include <iostream>\nint main() {\n    std::cout << \"Academic Sandbox: C++17 Execution Verified [42]\" << std::endl;\n    return 0;\n}\n",
        "filename": "exec_02_cpp.png"
    },
    {
        "label": "Node.js 20",
        "value": "node-js",
        "code": "console.log('Academic Sandbox: Node.js Execution Verified [42]');\n",
        "filename": "exec_03_nodejs.png"
    },
    {
        "label": "Go 1.22",
        "value": "go-sys",
        "code": "package main\nimport \"fmt\"\nfunc main() {\n    fmt.Println(\"Academic Sandbox: Go Execution Verified [42]\")\n}\n",
        "filename": "exec_04_go.png"
    },
    {
        "label": "Rust 1.78",
        "value": "rust-sys",
        "code": "fn main() {\n    println!(\"Academic Sandbox: Rust Execution Verified [42]\");\n}\n",
        "filename": "exec_05_rust.png"
    },
    {
        "label": "Python (In-Browser WASM)",
        "value": "python-wasm",
        "code": "print('Academic Sandbox: WASM In-Browser Offload Verified [42]')\n",
        "filename": "exec_06_wasm.png"
    }
]

async def capture_execution():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1440, "height": 900})
        page = await context.new_page()

        # Login as student
        await page.goto(f"{BASE_URL}/login")
        await page.wait_for_selector("input[type='email']", timeout=10000)
        await page.fill("input[type='email']", "student@polyglot.edu")
        await page.fill("input[type='password']", "student123")
        await page.click("button:has-text('Sign In')")
        await page.wait_for_timeout(1000)

        # Navigate to workspace
        await page.goto(f"{BASE_URL}/workspace")
        await page.wait_for_timeout(2000)

        for item in LANGUAGES_TO_TEST:
            print(f"Testing execution for {item['label']}...")
            # Select language from dropdown
            select_elem = page.locator("select").first
            await select_elem.select_option(value=item["value"])
            await page.wait_for_timeout(500)

            # Click Run Code
            run_btn = page.locator("button:has-text('Run Code')")
            if await run_btn.count() > 0:
                await run_btn.click()
                # Wait for execution output in terminal
                await page.wait_for_timeout(2500)

            path_public = os.path.join(OUTPUT_DIR, item["filename"])
            path_brain = os.path.join(BRAIN_DIR, item["filename"])
            await page.screenshot(path=path_public, full_page=True)
            await page.screenshot(path=path_brain, full_page=True)
            print(f"[CAPTURED] {item['filename']}")

        await browser.close()
        print("All language execution screenshots successfully captured!")

if __name__ == '__main__':
    asyncio.run(capture_execution())
