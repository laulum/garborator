"""
Garborator: a movie recommender that lets you choose how bad a movie you want.
Uses the MovieLens 100K dataset, downloaded when the program starts.
"""

import io
import random
import re
import urllib.request
import zipfile

import pandas as pd

ML100K_URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"


# ---------- Data ----------

def fix_title_formatting(title_str):
    # Strip the (YYYY) year from the end
    clean = re.sub(r"\s*\(\d{4}\)", "", title_str).strip()

    # Move trailing articles to the front ("Shining, The" -> "The Shining")
    match = re.match(r"^(.*),\s*(The|A|An)$", clean, re.IGNORECASE)
    if match:
        clean = f"{match.group(2)} {match.group(1)}"

    return clean


def load_movies():
    # 1. Download and load ML-100K in memory
    zbytes = urllib.request.urlopen(ML100K_URL).read()
    zf = zipfile.ZipFile(io.BytesIO(zbytes))

    with zf.open("ml-100k/u.item") as f_item:
        items = pd.read_csv(f_item, sep="|", header=None, encoding="latin-1",
                            usecols=[0, 1], names=["movieId", "title"])

    with zf.open("ml-100k/u.data") as f_data:
        ratings = pd.read_csv(f_data, sep="\t", header=None,
                              names=["userId", "movieId", "rating", "timestamp"])

    # 2. Extract year and clean up titles
    items["year"] = items["title"].str.extract(r"\((\d{4})\)").astype(float)
    items = items.dropna(subset=["year"])
    items["year"] = items["year"].astype(int)
    items["clean_title"] = items["title"].apply(fix_title_formatting)
    items["display_title"] = items["clean_title"] + " (" + items["year"].astype(str) + ")"

    # 3. Count and average rating per movie
    agg = ratings.groupby("movieId").agg(count=("rating", "count"), avg=("rating", "mean")).reset_index()
    movies = items.merge(agg, on="movieId", how="left").fillna({"count": 0, "avg": 0})

    # 4. Bayesian average: pulls movies with few ratings toward the overall mean
    mu = ratings["rating"].mean()
    m = 50  # prior strength
    movies["avg_bayes"] = (mu * m + movies["avg"] * movies["count"]) / (m + movies["count"])

    return movies


# ---------- Garborator ----------

GARBAGE_ART = r"""
         _______
        |.-----.|
        ||x . x||
        ||_.-._||
        `--)-(--`
       __[=== o]___
      |:::::::::::|\
      `-=========-`()
"""


def garborator(top_n: int = 5, min_count: int = 20):
    one_liners = [
        "Welcome. Lower your standards. I already did.",
        "Tonight's menu: questionable choices and emotional damage.",
        "We regret to inform you: the algorithm has no shame.",
        "If taste is a crime, you're getting a life sentence.",
        "Hold my beer. Actually… don't. This is serious garbage."
    ]

    reactions = {
        1:  ["You chose *quality*. Who hurt you?", "Okay, tasteful. We get it."],
        2:  ["Still respectable. Boring, but respectable.", "You're flirting with decency."],
        3:  ["A little spice. A little dignity.", "Mild chaos. Acceptable."],
        4:  ["We're entering 'weird but watchable' territory.", "Your taste is… flexible."],
        5:  ["Perfectly mid. Like an airline sandwich.", "Neutral evil. The comfort zone of disappointment."],
        6:  ["Ah. The 'I might regret this' setting.", "Your standards are slipping. Good."],
        7:  ["Spicy trash. The weekend special.", "Now we're cooking with dumpster fire."],
        8:  ["Certified garbage. Respect.", "This is the cinematic equivalent of eating glitter."],
        9:  ["Hazmat suit recommended.", "You're not watching movies—you're doing penance."],
        10: ["ABSOLUTE DUMPSTER INFERNO.", "We salute your commitment to chaos."]
    }

    print(GARBAGE_ART)
    print("🗑 WELCOME TO GARBORATOR 🗑")
    print(random.choice(one_liners))
    print("-----------------------------------")

    try:
        trash_level = int(input("How trashy do you want the movie? (1 = masterpiece, 10 = absolute garbage): "))
        decade = int(input("Choose a decade (1960, 1970, 1980, 1990): "))
    except ValueError:
        print("Invalid input. Please enter numbers.")
        return

    if trash_level < 1 or trash_level > 10:
        print("Trash level must be between 1 and 10.")
        return

    if decade not in [1960, 1970, 1980, 1990]:
        print("Decade must be 1960, 1970, 1980, or 1990.")
        return

    df = movies[
        (movies["year"] >= decade) &
        (movies["year"] <= decade + 9) &
        (movies["count"] >= min_count)
    ].copy()

    if df.empty:
        print("No movies found for that decade.")
        return

    print("\n" + random.choice(reactions[trash_level]))

    # Rank films within the decade: 0 = worst, 1 = best
    df["pct"] = df["avg_bayes"].rank(pct=True)

    # Each trash level gets its own tenth of the decade (level 1 → top 10%, level 10 → bottom 10%)
    target_pct = 1 - (trash_level - 0.5) / 10
    df["trash_distance"] = (df["pct"] - target_pct).abs()

    # Pool is about one level's worth of films, so neighbouring levels don't blend together
    pool_size = max(top_n, len(df) // 10)
    pool = df.sort_values("trash_distance").head(pool_size)
    picks = pool.sample(n=min(top_n, len(pool)))
    picks = picks.sort_values("trash_distance")

    print("\n🔥 YOUR GARBORATED RECOMMENDATIONS 🔥\n")
    for title in picks["display_title"]:
        print(f"  • {title}")


print("Loading MovieLens 100K…")
movies = load_movies()
garborator()
