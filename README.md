# Garborator 🗑️

The movie recommendation engine that you have always dreamed of.

Most recommenders try to find you the best movie. The Garborator lets you choose how bad you want it, from 1 (masterpiece) to 10 (absolute dumpster inferno), and picks films from the decade of your choice.

## How to run

```bash
pip install pandas
python garborator.py
```

The MovieLens 100K dataset (about 5 MB) is downloaded when the program starts, so it takes a few seconds before the questions appear.

## Example

```
Loading MovieLens 100K…

         _______
        |.-----.|
        ||x . x||
        ||_.-._||
        `--)-(--`
       __[=== o]___
      |:::::::::::|\
      `-=========-`()

🗑 WELCOME TO GARBORATOR 🗑
Tonight's menu: questionable choices and emotional damage.
-----------------------------------
How trashy do you want the movie? (1 = masterpiece, 10 = absolute garbage): 8
Choose a decade (1960, 1970, 1980, 1990): 1980

This is the cinematic equivalent of eating glitter.

🔥 YOUR GARBORATED RECOMMENDATIONS 🔥

  • Victor/Victoria (1982)
  • Star Trek IV: The Voyage Home (1986)
  • Pink Floyd - The Wall (1982)
  • Once Upon a Time in America (1984)
  • Escape from New York (1981)
```

## How it works

1. **Bayesian average.** Each film's average rating is pulled toward the overall mean, more strongly the fewer ratings it has. A handful of one-star votes can't make a film the worst of its decade.
2. **Percentiles within the decade.** Films are ranked against the other films of the chosen decade. Each trash level gets its own tenth: level 1 is the top 10%, level 10 the bottom 10%.
3. **A bit of randomness.** Five films are picked at random from the films closest to the chosen level, so you don't get the same list every time.

Why percentiles? The first version mapped trash levels straight onto the 1–5 rating scale. But after smoothing, every 1980s film sits between about 2.9 and 4.2, so levels 5–10 all returned the same films. Ranking within the decade gives every level its own films.

## Known limitations

- **The scale is relative.** Level 10 means "the least-loved films of the decade", not objectively bad ones. Cult classics can end up surprisingly low.
- **The data leans toward well-known films.** MovieLens 100K was collected in the late 1990s, and the Garborator only uses films with at least 20 ratings. Truly obscure trash isn't in the data.
- **Titles.** English articles are moved to the front ("Shining, The" → "The Shining"), but other languages' are not ("Boot, Das").
- **Decades.** Only the 1960s to the 1990s.

## Data and credits

Uses the [MovieLens 100K dataset](https://grouplens.org/datasets/movielens/100k/) by GroupLens Research: F. Maxwell Harper and Joseph A. Konstan (2015), *The MovieLens Datasets: History and Context*, ACM Transactions on Interactive Intelligent Systems 5(4). The data is downloaded from GroupLens and is not included in this repository.

Started as a side project during a Recommendation and Personalization Systems course assignment in the Ulysseus joint MBA in AI for Business Transformation (Universidad de Sevilla, 2026).
