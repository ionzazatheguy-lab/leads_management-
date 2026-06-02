# Lead Automation — Setup Guide

## What this does
Scrapes Google Maps for salons and gyms across India.
Saves results to `leads.csv` — open in Excel or Google Sheets.
No APIs. No payments. No accounts needed.

---

## Project Structure
```
lead_automation/
├── config.py            ← Filters + cities (edit this if needed)
├── run.py               ← Runner
├── requirements.txt
└── scraper/
    └── scraper.py       ← Google Maps scraper
```

---

## Setup (one time)

### 1. Activate your venv
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 2. Install
```bash
pip install -r requirements.txt
playwright install chromium
```
`playwright install chromium` downloads a headless browser (~170mb, one time only).

---

## Run
```bash
python run.py scrape
```

You'll see a state picker:
```
📍 Available states:
   1. Andhra Pradesh
   2. Assam
   3. Bihar
   ...

Enter state numbers (e.g. 1,3,5) or 'all':
```

Type `1` for one state, `1,4,7` for multiple, or `all` for everything.

Results save to `leads.csv` in the same folder — open it in Excel.

---

## leads.csv columns
| Column | Meaning |
|--------|---------|
| Business Name | Name from Google Maps |
| Phone | Phone number |
| Rating | Google rating |
| Reviews | Number of reviews |
| Address | Full address |
| City | City |
| State | Indian state |
| Type | hair salon / gym etc |
| Status | Always "New" — update manually |

---

## Config (config.py)
Change these if needed:
- `MIN_REVIEWS / MAX_REVIEWS` — filter by review count
- `MIN_RATING / MAX_RATING` — filter by rating
- `BUSINESS_TYPES` — what to search for
- `STATE_CITIES` — add/remove cities

---

## Cost
₹0. Nothing needed.
