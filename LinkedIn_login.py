import asyncio
import json
import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv()
SESSION_FILE = "session.json"

async def login():
    async with async_playwright() as p:
        # Asli Chrome use kar rahe hain aur automation flag off kar rahe hain
        browser = await p.chromium.launch(
            headless=False, 
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context()
        page = await context.new_page()

        print("🔗 LinkedIn login page khol rahe hain...")
        await page.goto("https://www.linkedin.com/login")

        try:
            await page.fill("#username", os.getenv("LINKEDIN_EMAIL"), timeout=5000)
            await page.fill("#password", os.getenv("LINKEDIN_PASSWORD"), timeout=5000)
            await page.click("button[type='submit']")
            print("✅ Auto-fill ho gaya")
        except Exception:
            print("⚠️ Auto-fill nahi hua. Manually ID/Password daalo browser me.")

        print("\n⏳ Login complete karo (CAPTCHA aaye toh solve karo).")
        
        # Yahan code rukega jab tak aap Enter nahi dabayenge
        input("👉 Jab browser me LinkedIn ka Home Feed (posts wala page) khul jaye, tab wapas yahan aakar ENTER dabao...")
        
        # Jab aap Enter dabayenge, tab session save hoga
        state = await context.storage_state()
        with open(SESSION_FILE, "w") as f:
            json.dump(state, f)

        print(f"\n✅ Session successfully saved → {SESSION_FILE}")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(login())