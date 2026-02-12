import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="Anime Popularity Trends",
    layout="wide"
)

# ---------------- Load Data ----------------
df = pd.read_csv("anime.csv")

st.title("AniData Explorer")

# ---------------- Sidebar Filters ----------------
st.sidebar.header("🔎 Filters")

# Genre filter
selected_genre = st.sidebar.multiselect(
    "Select Genre",
    options=sorted(df["genre"].unique()),
    default=sorted(df["genre"].unique())
)

# Search anime
search_text = st.sidebar.text_input("Search Anime Name")

# Sort option
sort_by = st.sidebar.selectbox(
    "Sort By",
    ["rating", "members", "episodes", "popularity"]
)

# ---------------- Apply Filters ----------------
filtered_df = df.copy()

if selected_genre:
    filtered_df = filtered_df[filtered_df["genre"].isin(selected_genre)]
else:
    filtered_df = filtered_df.iloc[0:0]  # empty dataframe safely

if search_text:
    filtered_df = filtered_df[
        filtered_df["name"].str.contains(search_text, case=False, na=False)
    ]

filtered_df = filtered_df.sort_values(by=sort_by, ascending=False)

# ---------------- Data Table ----------------
st.subheader("📊 Anime Dataset")
st.dataframe(filtered_df, width="stretch")

# Download button
st.download_button(
    "⬇ Download Filtered Data",
    filtered_df.to_csv(index=False),
    file_name="anime_filtered.csv",
    mime="text/csv"
)

# ---------------- KPIs (SAFE) ----------------
c1, c2, c3 = st.columns(3)

if filtered_df.empty:
    c1.metric("⭐ Avg Rating", "N/A")
    c2.metric("👥 Total Members", "0")
    c3.metric("🔥 Top Anime", "None")
    st.warning("⚠️ Please select at least one genre or change filters.")
    st.stop()   # ⛔ STOP before charts
else:
    c1.metric("⭐ Avg Rating", round(filtered_df["rating"].mean(), 2))
    c2.metric("👥 Total Members", int(filtered_df["members"].sum()))
    c3.metric("🔥 Top Anime", filtered_df.iloc[0]["name"])

# ---------------- Charts ----------------

# Rating Distribution
st.subheader("⭐ Rating Distribution")
fig1, ax1 = plt.subplots()
sns.histplot(filtered_df["rating"], bins=10, kde=True, ax=ax1)
st.pyplot(fig1)

# Genre Distribution
st.subheader("🎭 Genre Distribution")
fig2, ax2 = plt.subplots()
filtered_df["genre"].value_counts().plot.pie(
    autopct="%1.1f%%",
    ax=ax2
)
ax2.set_ylabel("")
st.pyplot(fig2)

# Episodes vs Rating
st.subheader("📈 Episodes vs Rating")
fig3, ax3 = plt.subplots()
sns.scatterplot(
    data=filtered_df,
    x="episodes",
    y="rating",
    hue="genre",
    ax=ax3
)
st.pyplot(fig3)

# Popularity vs Members
st.subheader("🔥 Popularity vs Members")
fig4, ax4 = plt.subplots()
sns.scatterplot(
    data=filtered_df,
    x="members",
    y="popularity",
    size="rating",
    ax=ax4
)
ax4.invert_yaxis()
st.pyplot(fig4)

# ---------------- Top Anime Table ----------------
st.subheader("🏆 Top 5 Rated Anime")
top_anime = filtered_df.sort_values(by="rating", ascending=False).head(5)
st.table(top_anime[["name", "rating", "members", "genre"]])

