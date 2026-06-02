"""
run.py

Usage:
  python run.py scrape   → scrape leads, saves to leads.csv
"""
import sys

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    if cmd == "scrape":
        from scraper.scraper import scrape_leads
        scrape_leads()
    else:
        print(__doc__)
