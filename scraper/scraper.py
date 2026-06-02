import asyncio
import csv
import os
import re
from playwright.async_api import async_playwright
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import *

CSV_FILE = "leads.csv"
HEADERS = ["Business Name", "Phone", "Rating", "Reviews", "Address", "City", "State", "Type", "Status"]

# ── CSV helpers ──────────────────────────────────────────────────────
def load_existing_phones():
    if not os.path.exists(CSV_FILE):
        return set()
    with open(CSV_FILE, newline='', encoding='utf-8') as f:
        return {row["Phone"] for row in csv.DictReader(f) if row.get("Phone")}

def append_lead(row):
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

def is_good_lead(name, rating, reviews):
    chains = ["lakme", "jawed habib", "vlcc", "gold's gym", "cult.fit",
              "anytime fitness", "snap fitness", "apollo"]
    if any(c in name.lower() for c in chains):
        return False
    return True

# ── Extract text safely ──────────────────────────────────────────────
async def try_text(page, *selectors, timeout=3000):
    for sel in selectors:
        try:
            el = page.locator(sel).first
            await el.wait_for(state="visible", timeout=timeout)
            return (await el.inner_text()).strip()
        except:
            pass
    return ""

async def try_attr(page, selector, attr, timeout=3000):
    try:
        el = page.locator(selector).first
        await el.wait_for(state="visible", timeout=timeout)
        return (await el.get_attribute(attr) or "").strip()
    except:
        return ""

# ── Scrape one query ─────────────────────────────────────────────────
async def scrape_query(context, query, city):
    leads = []
    url = f"https://www.google.com/maps/search/{(query + ' in ' + city + ' India').replace(' ', '+')}"
    page = await context.new_page()

    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)

        # Scroll to load more cards
        for _ in range(4):
            try:
                await page.locator('div[role="feed"]').evaluate("el => el.scrollTop += 2000")
                await page.wait_for_timeout(800)
            except:
                break

        # Get all place links from the feed
        links = await page.locator('div[role="feed"] a[href*="/maps/place/"]').all()
        hrefs = []
        for link in links:
            href = await link.get_attribute("href")
            if href and href not in hrefs:
                hrefs.append(href)

        print(f"    Found {len(hrefs)} places")

        for href in hrefs[:12]:
            detail = await context.new_page()
            try:
                await detail.goto(href, wait_until="domcontentloaded", timeout=45000)

                # Wait for the title to confirm page loaded
                try:
                    await detail.locator('h1').first.wait_for(state="visible", timeout=8000)
                except:
                    await detail.close()
                    continue

                # Name
                name = await try_text(detail, 'h1.DUwDvf', 'h1')

                # Rating — aria-label on the stars element is most reliable
                rating = ""
                try:
                    aria = await try_attr(detail, 'div.F7nice', 'aria-label')
                    match = re.search(r'([\d.]+)', aria)
                    if match:
                        rating = match.group(1)
                except:
                    pass
                if not rating:
                    rating = await try_text(detail, 'div.F7nice span[aria-hidden="true"]', 'span.MW4etd')

                # Reviews
                reviews = ""
                try:
                    rev_text = await try_text(detail, 'button[jsaction*="pane.reviewChart.moreReviews"]', 'span.UY7F9')
                    reviews = ''.join(filter(str.isdigit, rev_text.split()[0])) if rev_text else ""
                except:
                    pass

                # Phone — aria-label contains the number
                phone = ""
                try:
                    aria = await try_attr(detail, 'button[data-tooltip="Copy phone number"]', 'aria-label')
                    if not aria:
                        aria = await try_attr(detail, 'button[data-item-id*="phone"]', 'aria-label')
                    if aria:
                        phone = re.sub(r'[^\d+]', '', aria.replace("Phone:", "").strip())
                        if phone.startswith("0"):
                            phone = "+91" + phone[1:]
                        elif not phone.startswith("+"):
                            phone = "+91" + phone
                except:
                    pass

                # Address
                address = await try_text(detail,
                    'button[data-item-id="address"]',
                    'div[data-item-id="address"]')

                if name and phone:
                    leads.append({
                        "name": name, "phone": phone,
                        "rating": rating, "reviews": reviews,
                        "address": address
                    })
                    print(f"      → {name} | {phone} | ⭐{rating} ({reviews})")
                else:
                    print(f"      ⚠ Skipped (name={bool(name)} phone={bool(phone)})")

            except Exception as e:
                print(f"      ❌ {e}")
            finally:
                await detail.close()

    except Exception as e:
        print(f"    ⚠️  Page error: {e}")
    finally:
        await page.close()

    return leads

# ── State picker ─────────────────────────────────────────────────────
def pick_state():
    states = sorted(STATE_CITIES.keys())
    print("\n📍 Available states:")
    for i, s in enumerate(states, 1):
        print(f"  {i:2}. {s}")
    while True:
        try:
            choice = input("\nEnter state numbers (e.g. 1,3,5) or 'all': ").strip()
            if choice.lower() == "all":
                return list(STATE_CITIES.keys())
            return [states[int(c.strip()) - 1] for c in choice.split(",")]
        except (ValueError, IndexError):
            print("  ❌ Invalid, try again.")

# ── Main ─────────────────────────────────────────────────────────────
async def _scrape(states):
    print(f"\n🔍 Scraping: {', '.join(states)}")
    existing = load_existing_phones()
    new_leads = 0

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800},
            locale="en-IN"
        )

        for state in states:
            for city in STATE_CITIES.get(state, []):
                for btype in BUSINESS_TYPES:
                    print(f"\n  [{state}] {btype} in {city}")
                    leads = await scrape_query(context, btype, city)
                    for lead in leads:
                        if lead["phone"] in existing:
                            continue
                        if not is_good_lead(lead["name"], lead["rating"], lead["reviews"]):
                            continue
                        append_lead({
                            "Business Name": lead["name"],
                            "Phone":         lead["phone"],
                            "Rating":        lead["rating"],
                            "Reviews":       lead["reviews"],
                            "Address":       lead["address"],
                            "City":          city,
                            "State":         state,
                            "Type":          btype,
                            "Status":        "New"
                        })
                        existing.add(lead["phone"])
                        new_leads += 1

        await context.close()
        await browser.close()

    print(f"\n✅ Done — {new_leads} new leads saved to {CSV_FILE}")

def scrape_leads(states=None):
    if states is None:
        states = pick_state()
    asyncio.run(_scrape(states))

if __name__ == "__main__":
    scrape_leads()