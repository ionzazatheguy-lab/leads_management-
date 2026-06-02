import pandas as pd
import pyautogui
import webbrowser
import time
import urllib.parse
import sys

# ──────────────────────────────────────────
# CONFIG — edit these
# ──────────────────────────────────────────
CSV_FILE        = "../leads.csv"   # path to your exported CSV
DELAY_BETWEEN   = 20            # seconds between messages (don't go below 15)
PAGE_LOAD_WAIT  = 8             # seconds to wait for WhatsApp Web to load
YOUR_NAME       = "Avi"       # your name for sign-off
# ──────────────────────────────────────────


def format_phone(number) -> str:
    """Clean and format to international format."""
    number = str(number).strip().replace(" ", "").replace("-", "")
    if number.endswith(".0"):
        number = number[:-2]
    if number.startswith("+"):
        return number
    # Already has 91 prefix (12 digits) → just add +
    if len(number) == 12 and number.startswith("91"):
        return "+" + number
    if len(number) == 10:
        return "+91" + number
    return "+" + number


def build_message(name: str, address: str, city: str, biz_type: str) -> str:
    """Personalized message based on business type."""
    t = biz_type.strip().lower()

    if "gym" in t:
        msg = (
            f"Hi {name}! 👋\n\n"
            f"I build simple WhatsApp bots for gyms that auto-remind clients about appointments and pending payments — so you stop losing money to no-shows and forgotten dues.\n\n"
            f"Takes 10 mins to set up, saves hours every week.\n\n"
            f"Interested in a free demo? 🙌"
            f"Thanks,\n{YOUR_NAME}"
        )
    elif "salon" in t:
        msg = (
            f"Hi {name}! 👋\n\n"
            f"I build simple WhatsApp bots for salons that auto-remind clients about appointments and pending payments — so you stop losing money to no-shows and forgotten dues.\n\n"
            f"Takes 10 mins to set up, saves hours every week.\n\n"
            f"Interested in a free demo? 🙌"
            f"Thanks,\n{YOUR_NAME}"
        )
    else:
        msg = (
            f"Hi {name}! 👋\n\n"
            f"I came across your business in {city} and wanted to connect.\n\n "
            f"I'd love to explore how I can help grow your business.\n\n"
            f"Thanks,\n{YOUR_NAME}"
        )
    return msg


def send_whatsapp(phone: str, message: str):
    """Open WhatsApp Web with pre-filled message and hit Enter to send."""
    encoded = urllib.parse.quote(message)
    url = f"https://web.whatsapp.com/send?phone={phone}&text={encoded}"
    webbrowser.open(url)
    print(f"  ⏳ Waiting {PAGE_LOAD_WAIT}s for page to load...")
    time.sleep(PAGE_LOAD_WAIT)
    pyautogui.press("enter")
    time.sleep(1)
    pyautogui.hotkey("command", "w")  # close tab after sending
    print(f"  ✅ Sent!")
    time.sleep(2)


def main():
    try:
        df = pd.read_csv(CSV_FILE, encoding="utf-8-sig")
    except FileNotFoundError:
        print(f"❌ File '{CSV_FILE}' not found.")
        sys.exit(1)

    # Skip already-sent rows if you've added a "Sent" status
    pending = df[df["Status"].str.strip().str.lower() == "new"].copy()
    print(f"📋 {len(pending)} new contacts to message (out of {len(df)} total)\n")

    print("⚠️  Make sure WhatsApp Web is already logged in.")
    print("Press Enter when ready, or Ctrl+C to cancel...")
    input()

    for count, (i, row) in enumerate(pending.iterrows()):
        name    = str(row["Business Name"]).strip()
        phone   = format_phone(row["Phone"])
        address = str(row["Address"]).strip()
        city    = str(row["City"]).strip()
        biz     = str(row["Type"]).strip()

        print(f"\n[{count+1}/{len(pending)}] {name} | {phone} | {biz} | {city}")

        message = build_message(name, address, city, biz)
        print(f"  Preview: {message[:70].replace(chr(10), ' ')}...")

        send_whatsapp(phone, message)

        # Mark as sent in dataframe
        df.at[i, "Status"] = "Sent"

        if count < len(pending) - 1:
            print(f"  ⏳ Waiting {DELAY_BETWEEN}s before next...")
            time.sleep(DELAY_BETWEEN)

    # Save updated status back to CSV
    df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")
    print(f"💾 CSV saved to {CSV_FILE}")
    print(f"\n🎉 Done! CSV updated with 'Sent' status.")


if __name__ == "__main__":
    main()