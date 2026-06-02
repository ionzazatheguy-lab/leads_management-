"""
Scores Delhi gyms for WhatsApp chatbot viability (appointments + payment reminders).
High score = independent gym, active customer base, right size, not a chain.

Scoring:
- Rating 4.5+: +3 | 4.0-4.4: +2 | 3.5-3.9: +1
- Reviews 100-500: +3 (sweet spot - busy but not mega chain) | 50-99: +2 | 500+: +1 | <50: +1
- Independent (not chain): +3
- Status = New (not yet contacted): +2
- Fitness center / gym type: +1
- City: Rohini +1 (local focus)
"""

import csv

INPUT_CSV = "leads.csv"
OUTPUT_CSV = "delhi_gyms_viability.csv"

CHAIN_KEYWORDS = [
    "cult", "anytime fitness", "snap fitness", "gold's gym",
    "fitness first", "f45", "orange theory", "planet fitness",
    "powerhouse", "crossfit"
]

def is_chain(name):
    name_lower = name.lower()
    return any(c in name_lower for c in CHAIN_KEYWORDS)

def score_gym(row):
    name = row.get('Business Name', '')
    score = 0
    reasons = []

    # Chain penalty
    if is_chain(name):
        return -99, ["chain - skip"]

    # Rating
    try:
        rating = float(row.get('Rating', 0) or 0)
        if rating >= 4.5:
            score += 3; reasons.append(f"rating {rating} ★★★")
        elif rating >= 4.0:
            score += 2; reasons.append(f"rating {rating} ★★")
        elif rating >= 3.5:
            score += 1; reasons.append(f"rating {rating} ★")
    except:
        pass

    # Reviews (sweet spot = 50-500)
    try:
        reviews = float(row.get('Reviews', 0) or 0)
        if 100 <= reviews <= 500:
            score += 3; reasons.append(f"{int(reviews)} reviews (sweet spot)")
        elif 50 <= reviews < 100:
            score += 2; reasons.append(f"{int(reviews)} reviews (moderate)")
        elif reviews > 500:
            score += 1; reasons.append(f"{int(reviews)} reviews (high-traffic)")
        elif reviews > 0:
            score += 1; reasons.append(f"{int(reviews)} reviews (new)")
        else:
            reasons.append("no review count")
    except:
        pass

    # Not yet contacted
    if row.get('Status', '').strip().lower() == 'new':
        score += 2; reasons.append("not contacted yet")

    # Business type
    typ = row.get('Type', '').lower()
    if 'gym' in typ or 'fitness' in typ:
        score += 1; reasons.append("gym/fitness")

    # Independent gym bonus (no chain markers)
    score += 3; reasons.append("independent")

    return score, reasons

def main():
    gyms = []
    with open(INPUT_CSV, encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            state = row.get('State', '').lower()
            typ = row.get('Type', '').lower()
            if state == 'delhi' and ('gym' in typ or 'fitness' in typ):
                gyms.append(row)

    print(f"Total Delhi gyms: {len(gyms)}")

    scored = []
    for gym in gyms:
        score, reasons = score_gym(gym)
        if score >= 0:
            scored.append({
                **gym,
                'Viability Score': score,
                'Why': '; '.join(reasons)
            })

    scored.sort(key=lambda x: x['Viability Score'], reverse=True)

    headers = ['Viability Score', 'Business Name', 'Phone', 'Rating', 'Reviews',
               'City', 'Address', 'Status', 'Why']

    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(scored)

    print(f"Saved {len(scored)} gyms to {OUTPUT_CSV}")
    print("\nTop 10:")
    for g in scored[:10]:
        print(f"  [{g['Viability Score']}] {g['Business Name']} | {g['City']} | {g['Rating']}★ | {g['Reviews']} reviews")

if __name__ == "__main__":
    main()
