# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

Lead generation pipeline for selling WhatsApp chatbot automation (appointment booking + payment reminders) to gyms and salons across India. Scrapes Google Maps → saves to `leads.csv` → sends WhatsApp messages via WhatsApp Web automation.

## Commands

```bash
# Activate venv first (always required)
source venv/bin/activate

# Scrape Google Maps leads
python run.py scrape

# Find Instagram profiles for Rohini gyms
python instagram_scraper.py

# Score Delhi gyms for viability (WhatsApp bot sales)
python viability_scorer.py

# Send WhatsApp messages (requires WhatsApp Web open in browser)
cd "whatsapp_msg sender" && python script_sender.py

# Mark rows as sent manually
cd "whatsapp_msg sender" && python mark_sent.py
```

## Architecture

**Data flow:** `config.py` → `scraper/scraper.py` → `leads.csv` → `whatsapp_msg sender/script_sender.py`

- **`config.py`** — single source of truth for filters (rating, reviews, business types) and target cities per state. Edit here to change what gets scraped.
- **`scraper/scraper.py`** — Playwright-based async scraper. Searches Google Maps, scrolls the results feed, visits each place detail page to extract name/phone/rating/reviews/address. Deduplicates by phone number. Appends to `leads.csv` (never overwrites).
- **`run.py`** — thin CLI wrapper; only command is `scrape`.
- **`whatsapp_msg sender/script_sender.py`** — reads `leads.csv`, filters rows where `Status == "New"`, opens WhatsApp Web URLs with pre-filled messages, uses `pyautogui` to press Enter. Updates `Status` to `"Sent"` after each send. Requires WhatsApp Web already logged in. Mac-only (uses `command+w` to close tabs).
- **`instagram_scraper.py`** — generates candidate Instagram handles from gym names, verifies them by fetching IG profile pages directly (no login, no search engine needed). Outputs `rohini_gyms_instagram.csv` with handle, followers, posts, confidence level.
- **`viability_scorer.py`** — scores Delhi gyms from `leads.csv` for sales viability. Outputs `delhi_gyms_viability.csv` sorted by score descending.

## leads.csv

Central data store. `Status` column drives everything: `"New"` = unsent, `"Sent"` = messaged. Never delete rows — mark as Sent instead. All scrapers/senders read and write this file.

## Key details

- `DELAY_BETWEEN = 20` seconds in `script_sender.py` — do not reduce below 15 to avoid WhatsApp bans.
- Chain gyms (cult, gold's gym, anytime fitness, etc.) are filtered out in `viability_scorer.py` and `scraper.py` — they're not viable sales targets.
- Instagram scraper uses mobile User-Agent to get meta description bios without login. Confidence: `high` = 2+ name word matches or 100+ followers; `medium` = has posts; `low` = handle exists but unverified.
- Phone numbers in `leads.csv` are stored with country code prefix (e.g., `919999123456` = +91 99991 23456).

## Git

Always push to git and GitHub regularly after changes.
