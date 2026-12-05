"""
Collect public player reviews of Match Villains (Good Job Games)
from Google Play and the App Store, and save them to data/reviews.csv.

Run:
    pip install google-play-scraper pandas requests
    python collect_reviews.py

Sources
- Google Play: via the google-play-scraper package (English reviews, US store, newest first).
- App Store: Apple's public customer-reviews RSS feed (up to 500 most recent reviews per country).
"""
import time
from pathlib import Path

import pandas as pd
import requests
from google_play_scraper import Sort, reviews

PLAY_ID = "com.goodjobgames.matchvillains"
APPSTORE_ID = "6479752688"
APPSTORE_COUNTRIES = ["us", "gb", "ca", "au"]
PLAY_TARGET = 6000  # how many Google Play reviews to fetch


def fetch_google_play(target: int = PLAY_TARGET) -> pd.DataFrame:
    rows, token = [], None
    while len(rows) < target:
        batch, token = reviews(PLAY_ID, lang="en", country="us", sort=Sort.NEWEST,
                               count=min(200, target - len(rows)), continuation_token=token)
        if not batch:
            break
        rows += batch
        print(f"Google Play: {len(rows)} reviews")
        if token is None:
            break
        time.sleep(0.5)
    df = pd.DataFrame(rows)
    return pd.DataFrame({
        "store": "google_play",
        "country": "us",
        "date": pd.to_datetime(df["at"]),
        "rating": df["score"],
        "title": None,
        "text": df["content"],
        "app_version": df["reviewCreatedVersion"],
        "thumbs_up": df["thumbsUpCount"],
    })


def fetch_app_store() -> pd.DataFrame:
    rows = []
    for country in APPSTORE_COUNTRIES:
        for page in range(1, 11):  # Apple serves at most 10 pages of 50
            url = (f"https://itunes.apple.com/{country}/rss/customerreviews/"
                   f"page={page}/id={APPSTORE_ID}/sortby=mostrecent/json")
            r = requests.get(url, timeout=30)
            if r.status_code != 200:
                break
            entries = r.json().get("feed", {}).get("entry", [])
            if isinstance(entries, dict):
                entries = [entries]
            entries = [e for e in entries if "im:rating" in e]  # first entry can be the app itself
            if not entries:
                break
            for e in entries:
                rows.append({
                    "store": "app_store",
                    "country": country,
                    "date": pd.to_datetime(e["updated"]["label"]),
                    "rating": int(e["im:rating"]["label"]),
                    "title": e["title"]["label"],
                    "text": e["content"]["label"],
                    "app_version": e["im:version"]["label"],
                    "thumbs_up": int(e.get("im:voteCount", {}).get("label", 0)),
                })
            print(f"App Store {country}: page {page}, total {len(rows)}")
            time.sleep(0.5)
    return pd.DataFrame(rows)


def main() -> None:
    frames = []
    try:
        frames.append(fetch_google_play())
    except Exception as exc:  # keep going if one store fails
        print("Google Play failed:", exc)
    try:
        frames.append(fetch_app_store())
    except Exception as exc:
        print("App Store failed:", exc)
    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_localize(None)
    df = df.dropna(subset=["text"]).drop_duplicates(subset=["store", "text", "date"])
    out = Path(__file__).parent / "data" / "reviews.csv"
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    print(f"\nSaved {len(df)} reviews to {out}")
    print(df.groupby("store")["rating"].agg(["count", "mean"]).round(2))


if __name__ == "__main__":
    main()
