import asyncio
import json
import re
from datetime import datetime
import pandas as pd
from playwright.async_api import async_playwright

SESSION_FILE = "session.json"
CSV_FILE = "recruiters.csv"

# Keywords thoda simple rakhe hain taaki zyada posts milein
KEYWORDS = "Java Developer C2C"

SEARCH_URL = (
    f"https://www.linkedin.com/search/results/content/"
    f"?keywords={KEYWORDS.replace(' ', '%20')}"
    f"&datePosted=%22past-24h%22"
    f"&sortBy=%22date_posted%22"
)

EMAIL_REGEX = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

async def scrape():
    with open(SESSION_FILE) as f:
        state = json.load(f)

    async with async_playwright() as p:
        # Headless=False taaki aapko browser dikhe kya ho raha hai
        browser = await p.chromium.launch(headless=False, channel="chrome")
        context = await browser.new_context(storage_state=state)
        page = await context.new_page()

        print("🔍 LinkedIn search kar rahe hain...")
        await page.goto(SEARCH_URL, timeout=60000)
        
        # Posts load hone ka wait
        await page.wait_for_timeout(15000)

        # Scroll 5 times taaki purane posts bhi load ho
        for i in range(5):
            await page.mouse.wheel(0, 3000)
            await page.wait_for_timeout(2000)
            print(f"   Scroll {i+1}/5 done")

        # Naya selector use kar rahe hain
        cards = await page.query_selector_all("div[role='listitem']")
        print(f"📋 Total {len(cards)} posts mile")

        results = []
        for card in cards:
            try:
                text = await card.inner_text()
                
                # Email check karo
                emails = re.findall(EMAIL_REGEX, text)
                if not emails:
                    continue

                results.append({
                    "recruiter_name": "Unknown",
                    "recruiter_email": emails[0],
                    "post_url": "",
                    "job_description": text[:2000],
                    "email_sent_status": "pending",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
            except Exception:
                continue

        if results:
            df = pd.DataFrame(results).drop_duplicates(subset=["recruiter_email"])
            df.to_csv(CSV_FILE, index=False)
            print(f"✅ {len(df)} recruiters saved → {CSV_FILE}")
        else:
            print("⚠️ Koi email nahi mili in posts me. Shayad posts me email nahi hai.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape())