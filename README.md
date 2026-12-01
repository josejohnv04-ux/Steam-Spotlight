# Steam Spotlight

**Live Web App:** [Open Steam Spotlight on Streamlit](https://steam-spotlight-vg8sc7vcvrfqb8evysmruh.streamlit.app)

My app helps Steam’s store team decide what games should be on the front page by filtering for recent releases (2020–2024) with strong review momentum, identifying titles with the largest player bases, and scoring critic reception using the Gemini LLM API.

> A course project for **MIST 4600: Computer Programming in Business** at the University of Georgia's Terry College of Business (Fall 2026).

## Problem
Steam’s storefront merchandising team must decide which games to feature on the front page to maximize player engagement and store revenue. With thousands of titles on the platform, manually cross-referencing player ratings, active player volume, and live deal or critic data across separate sources is slow and inconsistent. Without an automated ranking tool, high-converting games with strong community momentum or rare price drops can easily be overlooked.

## What it does

The app answers three sub-questions with the data, then puts the answers together into a shortlist.

| # | Sub-question | How the app answers it |
|---|---|---|
| 1 | **Recency:** which recent releases (2020–2024) maintain strong active momentum? | Filters the catalog for games released between 2020 and 2024 and sorts them by total review count to surface the top 5 titles (pandas) |
| 2 | **Players:** of those recent releases, which ones have the largest player bases? | Keeps recent releases with at least 80% positive reviews and 2,000,000+ estimated owners, then compares them against the catalog's average owner baseline (pandas) |
| 3 | **Critics:** what do critics say about the shortlisted games (rave, mixed, or weak)? | Sends each game's text description to Gemini and accepts only three answers: rave, mixed, or weak |

**Together:** the 5 most-reviewed recent blockbusters with large player bases, each with its Gemini critic rating, plus the ones that are best for Steam's front page. Saved to `front_page_picks.csv`.

## Data
This project uses `steam_games.csv`, a course-specific subset containing the 1,000 most-reviewed titles from the [Steam Games Dataset](https://www.kaggle.com/datasets/artermiloff/steam-games-dataset) on Kaggle (collected in March 2025 and distributed under the MIT License).

## Built with
- Python and pandas, in Google Colab (`Steam_Spotlight.ipynb`)
- Streamlit and Streamlit Community Cloud (`app.py`)
- My outside tool: Google Gemini API (`google-genai`)

## How to run it
1. Click **Open in Colab** above, or open `Steam_Spotlight.ipynb` from this repository in Google Colab.
2. Put `steam_games.csv` (in this repository) in your Google Drive, in the same folder as the notebook (or let the notebook load it automatically from GitHub).
3. Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com) (use a personal Gmail account). In Colab, click the key icon on the left (**Secrets**), add a secret named `GOOGLE_API_KEY` with your key as its value, and turn on **Notebook access**.
4. Choose **Runtime → Run all**. Allow access to Google Drive when Colab asks. The last cell takes about 30 seconds.

## Example output
```text
Black Myth: Wukong: $59.99, 50,000,000+ owners, critics say unknown
ELDEN RING: $59.99, 20,000,000+ owners, critics say rave
Cyberpunk 2077: $59.99, 20,000,000+ owners, critics say mixed
Baldur's Gate 3: $59.99, 20,000,000+ owners, critics say weak
Phasmophobia: $19.99, 10,000,000+ owners, critics say mixed

Best for Steam's front page:
- ELDEN RING

## AI Use Disclosure

* **I used AI tools:** Yes
* **Tools:** Gemini
* **What I asked:** to help structure the notebook's code and markdown cells around my proposal, write helper functions for my sub-questions and Gemini API calls, build the `FrontPagePick` class, and troubleshoot Colab setup and Secret errors.
* **What I added, changed, or fixed in the AI's output:** chose the target user, business decision, and custom recency sub-question; defined the filtering cutoffs (2020–2024 release years, 80%+ positive reviews, and 2,000,000+ estimated owners); customized the `recent_momentum` and `filter_high_players` functions; configured the `GOOGLE_API_KEY` secret and Drive/GitHub data loading; and verified all outputs against `steam_games.csv`.
* **What I designed and wrote entirely myself:** the project concept (*Steam Spotlight*), the three sub-questions, the filtering thresholds, and the final front-page recommendation based on the live results.
* **I understand every line of code I am submitting:** Yes

## Author
John Jose
