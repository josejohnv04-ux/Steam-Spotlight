import time
import pandas as pd
import streamlit as st
from google import genai

st.set_page_config(page_title="Steam Spotlight", page_icon="🎮", layout="wide")

st.title("🎮 Steam Spotlight")
st.markdown(
    "**Helping Steam’s store team decide what games to feature on the front page** "
    "by filtering for recent releases (2020–2024), strong player volume, and Gemini critic reception."
)

# Load dataset directly from the repo
@st.cache_data
def load_data():
    return pd.read_csv("steam_games.csv")

games = load_data()

# Sidebar filters
st.sidebar.header("Filter Criteria")
year_range = st.sidebar.slider("Release Year Range", 2015, 2024, (2020, 2024))
min_pos = st.sidebar.slider("Minimum Positive Reviews (%)", 50, 99, 80)
min_owners = st.sidebar.selectbox(
    "Minimum Estimated Owners",
    options=[500000, 1000000, 2000000, 5000000, 10000000],
    index=2,
    format_func=lambda x: f"{x:,}+"
)

# Sub-question 1: Recency
def recent_momentum(df, start_year, end_year, n=5):
    recent = df[(df["release_year"] >= start_year) & (df["release_year"] <= end_year)]
    top = recent.sort_values("num_reviews_total", ascending=False)
    return top[["name", "release_year", "num_reviews_total", "pct_pos_total"]].head(n)

# Sub-question 2: Players
def filter_high_players(df, start_year, end_year, min_pct, owners_cutoff):
    recent = df[(df["release_year"] >= start_year) & (df["release_year"] <= end_year)]
    well_reviewed = recent[recent["pct_pos_total"] >= min_pct]
    popular_recent = well_reviewed[well_reviewed["owners_low"] >= owners_cutoff]
    return popular_recent, round(recent["owners_low"].mean())

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Recent Momentum (Top 5 by Reviews)")
    st.dataframe(recent_momentum(games, year_range[0], year_range[1]), use_container_width=True)

popular_recent, avg_owners = filter_high_players(
    games, year_range[0], year_range[1], min_pos, min_owners
)

with col2:
    st.subheader("2. High-Player Blockbusters")
    st.metric("Qualifying Games", len(popular_recent), f"Avg recent owners: {avg_owners:,}")
    st.dataframe(
        popular_recent[["name", "owners_low", "pct_pos_total"]].head(5),
        use_container_width=True
    )

# Sub-question 3: Critics (Gemini) + FrontPagePick Class
st.divider()
st.subheader("3. Gemini Critic Tone & Front-Page Shortlist")

TONES = ["rave", "mixed", "weak"]

class FrontPagePick:
    def __init__(self, name, price, owners, tone):
        self.name = name
        self.price = price
        self.owners = owners
        self.tone = tone

    def good_for_front_page(self):
        return self.tone == "rave"

    def card(self):
        cost = "free" if self.price == 0 else f"${self.price:.2f}"
        return f"**{self.name}**: {cost} · {self.owners:,}+ owners · critics say `{self.tone}`"

def get_critic_tone(client, review_text):
    time.sleep(4)
    if pd.isna(review_text) or str(review_text).strip() == "":
        return "unknown"
    prompt = f"What do critics say about this game? Answer with one word: rave, mixed, or weak. Text: {review_text}"
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=prompt
        )
        answer = response.text.strip().lower().strip(".")
        return answer if answer in TONES else "unknown"
    except Exception as e:
        st.warning(f"Gemini API notice: {e}")
        return "unknown"

if st.button("Run Gemini Critic Shortlist (Top 5)", type="primary"):
    if "GOOGLE_API_KEY" not in st.secrets:
        st.error("Missing GOOGLE_API_KEY in Streamlit Secrets.")
    elif len(popular_recent) == 0:
        st.warning("No games match your current filters. Try lowering the minimums in the sidebar.")
    else:
        client = genai.Client(api_key=st.secrets["GOOGLE_API_KEY"])
        text_col = "reviews" if "reviews" in popular_recent.columns else "short_description"
        shortlist = popular_recent.sort_values("num_reviews_total", ascending=False).head(5).copy()

        with st.spinner("Asking Gemini to evaluate the top 5 candidates..."):
            shortlist["tone"] = shortlist[text_col].apply(lambda txt: get_critic_tone(client, txt))

        picks = [
            FrontPagePick(g["name"], g["price"], g["owners_low"], g["tone"])
            for g in shortlist.to_dict("records")
        ]

        for pick in picks:
            st.write(pick.card())

        st.success("**Best for Steam's front page:**")
        featured = [p.name for p in picks if p.good_for_front_page()]
        if featured:
            for name in featured:
                st.write(f"- 🏆 **{name}**")
        else:
            st.write("None of the top 5 received a 'rave' rating—consider featuring the highest-rated title above.")
