"""
Instagram finder for Rohini gyms.
Strategy: generate candidate handles from gym name, verify on Instagram directly.
Extracts bio/contact from public profile page.
"""

import csv
import re
import time
import requests

INPUT_CSV = "leads.csv"
OUTPUT_CSV = "rohini_gyms_instagram.csv"

HEADERS = [
    "Business Name", "Phone", "Rating", "Reviews", "Address",
    "Instagram Handle", "Instagram URL", "Followers", "Posts",
    "Confidence", "Bio Phone", "Bio Email", "Bio Text", "Notes"
]

SESSION_HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

def clean_name(name):
    """Remove common suffixes and clean up gym name for handle generation."""
    name = name.lower()
    # Remove common suffixes
    noise = [
        r'\|.*', r'-.*best gym.*', r',.*', r'the best gym.*',
        r'train like champions.*', r'sector \d+.*', r'gym.*rohini.*',
    ]
    for n in noise:
        name = re.sub(n, '', name, flags=re.IGNORECASE)
    name = re.sub(r'[^a-z0-9\s]', '', name).strip()
    return name

def generate_handles(gym_name):
    """Generate candidate Instagram handles from gym name."""
    base = clean_name(gym_name)
    words = base.split()
    candidates = []

    # Full name no spaces
    nospace = ''.join(words)
    candidates.append(nospace)
    candidates.append(nospace + 'gym')
    candidates.append(nospace + 'fitness')
    candidates.append(nospace + 'rohini')
    candidates.append(nospace + '_gym')
    candidates.append(nospace + '_fitness')

    # With underscores
    underscored = '_'.join(words)
    candidates.append(underscored)
    candidates.append(underscored + '_gym')
    candidates.append(underscored + '_rohini')

    # Dots
    dotted = '.'.join(words)
    candidates.append(dotted)

    # Abbreviation (first letters)
    if len(words) > 1:
        abbr = ''.join(w[0] for w in words)
        candidates.append(abbr + 'gym')
        candidates.append(abbr + 'fitness')

    # First 2 words
    if len(words) >= 2:
        two = ''.join(words[:2])
        candidates.append(two)
        candidates.append(two + 'gym')
        candidates.append(two + 'fitness')

    # Dedupe, max 25 chars (IG limit), min 3 chars
    seen = set()
    result = []
    for c in candidates:
        c = c[:25]
        if c not in seen and len(c) >= 3:
            seen.add(c)
            result.append(c)

    return result

def check_instagram_handle(session, handle):
    """Check if an Instagram handle exists and return profile data."""
    url = f"https://www.instagram.com/{handle}/"
    try:
        r = session.get(url, timeout=10, allow_redirects=True)

        if r.status_code == 404:
            return None
        if r.status_code != 200:
            return None

        content = r.text

        # 404 page check
        if 'Page Not Found' in content or 'page does not exist' in content.lower():
            return None

        # Extract bio from meta description
        bio = ""
        m = re.search(r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']', content, re.DOTALL)
        if m:
            bio = m.group(1)
        if not bio:
            m = re.search(r'<meta\s+property=["\']og:description["\']\s+content=["\'](.*?)["\']', content, re.DOTALL)
            if m:
                bio = m.group(1)

        # Extract page title for profile name
        title = ""
        m = re.search(r'<title>(.*?)</title>', content)
        if m:
            title = m.group(1)

        phones = re.findall(r'(?:\+91[-\s]?|91[-\s]?|0)?[6-9]\d{9}', bio.replace(' ', '').replace('-', ''))
        emails = re.findall(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}', bio)

        # Parse follower count from bio meta
        followers = 0
        posts = 0
        fm = re.search(r'([\d,]+)\s+Followers', bio)
        pm = re.search(r'([\d,]+)\s+Posts', bio)
        if fm:
            followers = int(fm.group(1).replace(',', ''))
        if pm:
            posts = int(pm.group(1).replace(',', ''))

        return {
            "handle": handle,
            "url": url,
            "bio": bio[:300],
            "title": title,
            "phones": list(set(phones)),
            "emails": list(set(emails)),
            "followers": followers,
            "posts": posts,
        }
    except Exception as e:
        return None

def find_instagram(session, gym_name, gym_phone=""):
    """Try candidate handles and return best match."""
    candidates = generate_handles(gym_name)

    for handle in candidates:
        result = check_instagram_handle(session, handle)
        if result:
            bio_lower = result['bio'].lower()
            name_words = clean_name(gym_name).split()

            # Verify it's likely the right gym: check if name words appear in bio/title
            title_lower = result['title'].lower()
            matches = sum(1 for w in name_words if len(w) > 3 and w in bio_lower + title_lower)
            followers = result.get('followers', 0)
            posts = result.get('posts', 0)

            # Accept if name matches OR handle matches AND has some activity
            if matches >= 1 or any(w in handle for w in name_words if len(w) > 3):
                confidence = "high" if (matches >= 2 or followers > 100) else ("medium" if posts > 0 else "low")
                print(f"  Found: @{handle} | {followers} followers | {posts} posts | confidence={confidence}")
                result['confidence'] = confidence
                return result

        time.sleep(0.5)

    return None

def main():
    gyms = []
    with open(INPUT_CSV, encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            city = row.get('City', '').lower()
            addr = row.get('Address', '').lower()
            typ = row.get('Type', '').lower()
            if ('rohini' in city or 'rohini' in addr) and ('gym' in typ or 'fitness' in typ):
                gyms.append(row)

    print(f"Processing {len(gyms)} Rohini gyms...")
    print("Strategy: guessing IG handles from gym names\n")

    session = requests.Session()
    session.headers.update(SESSION_HEADERS)

    results = []

    for i, gym in enumerate(gyms):
        name = gym['Business Name']
        print(f"[{i+1}/{len(gyms)}] {name}")

        candidates = generate_handles(name)
        print(f"  Trying {len(candidates)} handles: {', '.join(candidates[:5])}...")

        profile = find_instagram(session, name, gym.get('Phone', ''))

        if profile:
            results.append({
                "Business Name": name,
                "Phone": gym['Phone'],
                "Rating": gym['Rating'],
                "Reviews": gym['Reviews'],
                "Address": gym['Address'],
                "Instagram Handle": f"@{profile['handle']}",
                "Instagram URL": profile['url'],
                "Followers": profile.get('followers', ''),
                "Posts": profile.get('posts', ''),
                "Confidence": profile.get('confidence', ''),
                "Bio Phone": ', '.join(profile.get('phones', [])),
                "Bio Email": ', '.join(profile.get('emails', [])),
                "Bio Text": profile.get('bio', ''),
                "Notes": ""
            })
        else:
            print(f"  Not found via handle guessing")
            results.append({
                "Business Name": name,
                "Phone": gym['Phone'],
                "Rating": gym['Rating'],
                "Reviews": gym['Reviews'],
                "Address": gym['Address'],
                "Instagram Handle": "",
                "Instagram URL": "",
                "Followers": "",
                "Posts": "",
                "Confidence": "",
                "Bio Phone": "",
                "Bio Email": "",
                "Bio Text": "",
                "Notes": "Manual search needed"
            })

        time.sleep(1)

    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(results)

    found = sum(1 for r in results if r['Instagram Handle'])
    print(f"\nDone. {found}/{len(results)} found. Saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
