
import streamlit as st
import pandas as pd
import plotly.express as px
import urllib.parse

st.set_page_config(
    page_title="Spotify Music Analysis",
    page_icon="🎧",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background-color: #101b17;
    color: white;
}
h1, h2, h3 {
    color: #1DB954;
}
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #193b2b, #20543a);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #1DB954;
}
.stButton button, .stDownloadButton button {
    background-color: #1DB954;
    color: white;
    border-radius: 10px;
    border: none;
}
[data-testid="stSidebar"] {
    background-color: #14251d;
}
</style>
""", unsafe_allow_html=True)


# LOAD DATA
@st.cache_data
def load_data():
    data = pd.read_csv("dataset/dataset.csv")
    return data.drop(columns=["Unnamed: 0"], errors="ignore")


df = load_data()


# MALAYALAM ARTIST LIST
malayalam_artists = [
    "Vineeth Sreenivasan",
    "Sithara Krishnakumar",
    "K. S. Harisankar",
    "Job Kurian",
    "Shaan Rahman",
    "Hesham Abdul Wahab"
]

pattern = "|".join(malayalam_artists)

malayalam_data = df[
    df["artists"].fillna("").str.contains(
        pattern,
        case=False,
        regex=True
    )
]


# SESSION STATE
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "playlist" not in st.session_state:
    st.session_state.playlist = []


# LOGIN
if not st.session_state.logged_in:

    st.markdown(
        "<h1 style='text-align:center;'>🎧 SPOTIFY</h1>",
        unsafe_allow_html=True
    )

    st.title("Music Analysis")
    st.write("Discover music. Explore trends. Analyse data.")

    st.divider()

    st.subheader("Welcome Back!")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login", use_container_width=True):

        if username == "admin" and password == "1234":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Incorrect username or password.")

    st.caption("Demo Username: admin | Password: 1234")


else:

    # SIDEBAR
    st.sidebar.title("🎧 Spotify")
    st.sidebar.write("Music Analysis Dashboard")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Home",
            "Music Analytics",
            "Explore Songs",
            "Track Details",
            "Artist Details",
            "My Playlist",
            "Malayalam Artists",
            "About Project"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()


    # HOME
    if page == "Home":

        st.markdown("""
        <div style="
            background: linear-gradient(120deg, #14532d, #1DB954);
            padding: 35px;
            border-radius: 18px;
            color: white;
            margin-bottom: 25px;
        ">
            <h1 style="color:white;">
                🎧 Welcome to Spotify Music Analysis
            </h1>
            <p style="font-size:18px;">
                Discover songs, explore artists and uncover music trends.
            </p>
            <p>Explore your music world through data!</p>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        col1.metric("🎵 Total Songs", f"{len(df):,}")
        col2.metric(
            "🔥 Average Popularity",
            f"{df['popularity'].mean():.2f}"
        )
        col3.metric(
            "🎤 Total Artists",
            f"{df['artists'].nunique():,}"
        )

        st.divider()

        st.subheader("✨ Project Overview")

        overview1, overview2 = st.columns(2)

        overview1.info(
            "🎵 **Music Discovery**\n\n"
            "Explore songs, artists and different music genres."
        )

        overview2.info(
            "📊 **Data Insights**\n\n"
            "Understand popularity, danceability, energy and tempo."
        )

        st.divider()

        # TOP ARTISTS
        st.subheader("🏆 Top 10 Artists")

        top_artists = (
            df.groupby("artists")["popularity"]
            .mean()
            .nlargest(10)
            .reset_index()
        )

        fig = px.bar(
            top_artists,
            x="popularity",
            y="artists",
            orientation="h",
            color="popularity",
            color_continuous_scale="greens",
            title="Top Artists by Average Popularity"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # TOP POPULAR SONGS
        st.subheader("🔥 Top 10 Popular Songs")

        top_songs = df.nlargest(10, "popularity")[
            ["track_name", "artists", "popularity"]
        ]

        st.dataframe(top_songs, use_container_width=True)

        st.divider()

        # TOP MALAYALAM ARTIST SONGS
        st.subheader("🎶 Top 10 Songs by Selected Malayalam Artists")

        if not malayalam_data.empty:

            top_malayalam = (
                malayalam_data
                .sort_values("popularity", ascending=False)
                .drop_duplicates(subset=["track_name", "artists"])
                .head(10)
            )

            st.dataframe(
                top_malayalam[
                    ["track_name", "artists", "popularity"]
                ],
                use_container_width=True
            )

            st.download_button(
                "📥 Download Top Malayalam Artist Songs",
                data=top_malayalam.to_csv(index=False).encode("utf-8"),
                file_name="top_malayalam_artist_songs.csv",
                mime="text/csv"
            )

        else:
            st.info(
                "No matching songs by the selected artists were found "
                "in this dataset."
            )


    # MUSIC ANALYTICS
    elif page == "Music Analytics":

        st.title("📊 Music Analytics")

        genres = ["All Genres"] + sorted(
            df["track_genre"].dropna().unique().tolist()
        )

        selected_genre = st.selectbox("Select Genre", genres)

        popularity_range = st.slider(
            "Select Popularity Range",
            0,
            100,
            (0, 100)
        )

        if selected_genre == "All Genres":
            data = df.copy()
        else:
            data = df[df["track_genre"] == selected_genre].copy()

        data = data[
            data["popularity"].between(
                popularity_range[0],
                popularity_range[1]
            )
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric("Songs", f"{len(data):,}")

        col2.metric(
            "Average Popularity",
            f"{data['popularity'].mean():.2f}"
            if not data.empty else "0"
        )

        col3.metric("Artists", f"{data['artists'].nunique():,}")

        st.download_button(
            "📥 Download Filtered Data",
            data=data.to_csv(index=False).encode("utf-8"),
            file_name="spotify_analytics_data.csv",
            mime="text/csv"
        )

        if not data.empty:

            st.subheader("💃 Danceability vs Energy")

            scatter = data.sample(
                n=min(1000, len(data)),
                random_state=42
            )

            fig1 = px.scatter(
                scatter,
                x="danceability",
                y="energy",
                color="popularity",
                hover_data=["track_name", "artists"],
                color_continuous_scale="greens"
            )

            st.plotly_chart(fig1, use_container_width=True)

            st.subheader("📈 Popularity Distribution")

            fig2 = px.histogram(
                data,
                x="popularity",
                nbins=20,
                color_discrete_sequence=["#1DB954"]
            )

            st.plotly_chart(fig2, use_container_width=True)

            st.subheader("🎼 Tempo Analysis")

            fig3 = px.histogram(
                data,
                x="tempo",
                nbins=30,
                color_discrete_sequence=["#20C997"]
            )

            st.plotly_chart(fig3, use_container_width=True)

            st.subheader("🎵 Popular Genres")

            top_genres = data["track_genre"].value_counts().head(10)

            fig4 = px.pie(
                values=top_genres.values,
                names=top_genres.index,
                color_discrete_sequence=px.colors.sequential.Greens
            )

            st.plotly_chart(fig4, use_container_width=True)

        else:
            st.warning("No songs found for selected filters.")


    # EXPLORE SONGS
    elif page == "Explore Songs":

        st.title("🔍 Explore Songs")

        search = st.text_input("Search song or artist")

        if search:
            results = df[
                df["track_name"].fillna("").str.contains(search, case=False, na=False)
                |
                df["artists"].fillna("").str.contains(search, case=False, na=False)
            ]

            st.write(f"Results found: {len(results):,}")

            st.dataframe(
                results[
                    ["track_name", "artists", "track_genre", "popularity"]
                ],
                use_container_width=True
            )

            st.subheader("🎧 Listen on Spotify")

            for _, song in results.head(10).iterrows():
                song_name = str(song["track_name"])
                artist_name = str(song["artists"])
                query = urllib.parse.quote(f"{song_name} {artist_name}")
                spotify_url = f"https://open.spotify.com/search/{query}"

                st.link_button(
                    f"▶ Play {song_name}",
                    spotify_url
                )

            st.download_button(
                "📥 Download Search Results",
                data=results.to_csv(index=False).encode("utf-8"),
                file_name="spotify_search_results.csv",
                mime="text/csv"
            )

        else:
            st.info("Enter a song name or artist to search.")


    # TRACK DETAILS
    elif page == "Track Details":

        st.title("🎵 Track Details")

        song_options = (
            df["track_name"].dropna().drop_duplicates().sort_values().tolist()
        )

        selected_song = st.selectbox("Choose a Song", song_options)

        song_data = df[df["track_name"] == selected_song]

        if not song_data.empty:
            song = song_data.iloc[0]

            st.subheader(f"🎧 {song['track_name']}")
            st.write(f"**Artist:** {song['artists']}")
            st.write(f"**Album:** {song['album_name']}")
            st.write(f"**Genre:** {song['track_genre']}")

            col1, col2, col3 = st.columns(3)

            col1.metric("Popularity", f"{song['popularity']}/100")
            col2.metric("Danceability", f"{song['danceability']:.2f}")
            col3.metric("Energy", f"{song['energy']:.2f}")

            col4, col5, col6 = st.columns(3)

            col4.metric("Tempo", f"{song['tempo']:.2f} BPM")
            col5.metric("Valence", f"{song['valence']:.2f}")
            col6.metric("Acousticness", f"{song['acousticness']:.2f}")

            feature_data = pd.DataFrame({
                "Feature": [
                    "Danceability", "Energy", "Valence",
                    "Acousticness", "Instrumentalness",
                    "Speechiness", "Liveness"
                ],
                "Value": [
                    song["danceability"], song["energy"],
                    song["valence"], song["acousticness"],
                    song["instrumentalness"], song["speechiness"],
                    song["liveness"]
                ]
            })

            fig = px.bar(
                feature_data,
                x="Feature",
                y="Value",
                color="Value",
                color_continuous_scale="greens",
                range_y=[0, 1]
            )

            st.plotly_chart(fig, use_container_width=True)

            track_query = urllib.parse.quote(
                f"{song['track_name']} {song['artists']}"
            )
            st.link_button(
                "▶ Find this track on Spotify",
                f"https://open.spotify.com/search/{track_query}"
            )

            st.download_button(
                "📥 Download Track Details",
                data=song_data.to_csv(index=False).encode("utf-8"),
                file_name="spotify_track_details.csv",
                mime="text/csv"
            )


    # ARTIST DETAILS
    elif page == "Artist Details":

        st.title("🎤 Artist Details")

        artist_options = sorted(
            df["artists"].dropna().unique().tolist()
        )

        selected_artist = st.selectbox("Choose an Artist", artist_options)

        artist_data = df[df["artists"] == selected_artist]

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Songs", len(artist_data))

        col2.metric(
            "Average Popularity",
            f"{artist_data['popularity'].mean():.2f}"
        )

        col3.metric(
            "Genres",
            artist_data["track_genre"].nunique()
        )

        st.subheader("🔥 Top Songs")

        top_artist_songs = artist_data.nlargest(10, "popularity")[
            ["track_name", "track_genre", "popularity"]
        ]

        st.dataframe(top_artist_songs, use_container_width=True)

        st.download_button(
            "📥 Download Artist Songs",
            data=artist_data.to_csv(index=False).encode("utf-8"),
            file_name="artist_songs.csv",
            mime="text/csv"
        )


    # MY PLAYLIST
    elif page == "My Playlist":

        st.title("💚 My Playlist")

        st.write("Create your own playlist using songs in the dataset.")

        song_options = (
            df["track_name"].dropna().drop_duplicates().sort_values().tolist()
        )

        selected_song = st.selectbox(
            "Choose a Song to Add",
            song_options,
            key="playlist_song"
        )

        if st.button("➕ Add to My Playlist"):

            if selected_song not in st.session_state.playlist:
                st.session_state.playlist.append(selected_song)
                st.success("Song added to your playlist!")
            else:
                st.info("This song is already in your playlist.")

        st.divider()

        st.subheader("🎵 Your Songs")

        if st.session_state.playlist:

            playlist_data = df[
                df["track_name"].isin(st.session_state.playlist)
            ].drop_duplicates(subset=["track_name"])

            st.metric("Songs in Playlist", len(st.session_state.playlist))

            st.dataframe(
                playlist_data[
                    ["track_name", "artists", "track_genre", "popularity"]
                ],
                use_container_width=True
            )

            remove_song = st.selectbox(
                "Select a Song to Remove",
                st.session_state.playlist
            )

            if st.button("❌ Remove Song"):
                st.session_state.playlist.remove(remove_song)
                st.rerun()

            st.download_button(
                "📥 Download My Playlist",
                data=playlist_data.to_csv(index=False).encode("utf-8"),
                file_name="my_spotify_playlist.csv",
                mime="text/csv"
            )

            if st.button("🗑️ Clear Entire Playlist"):
                st.session_state.playlist = []
                st.rerun()

        else:
            st.info("Your playlist is empty. Add your first song!")


    # MALAYALAM ARTISTS
    elif page == "Malayalam Artists":

        st.title("🎤 Malayalam Artists")

        if not malayalam_data.empty:

            st.metric("Songs Found", len(malayalam_data))

            st.dataframe(
                malayalam_data[
                    ["track_name", "artists", "track_genre", "popularity"]
                ].drop_duplicates(),
                use_container_width=True
            )

        else:
            st.info("No matching artists found in this dataset.")


    # ABOUT PROJECT
    elif page == "About Project":

        st.title("ℹ️ About Project")

        st.subheader("Spotify Music Analysis")

        st.write("""
        This project analyses Spotify music data using Python.

        **Technologies Used**
        - Python
        - Pandas
        - NumPy
        - Plotly
        - Streamlit

        **Project Features**
        - Music statistics
        - Artist popularity analysis
        - Genre analysis
        - Music trend visualisation
        - Song search
        - Track details
        - Artist details
        - Personal playlist
        - CSV downloads
        - Top 10 songs by selected Malayalam artists
        """)

        st.success("Thank you for exploring our project!")


    # FOOTER
    st.divider()

    st.markdown("""
    <div style="text-align:center; padding:15px; color:#1DB954;">
        <h4>🎧 Spotify Music Analysis</h4>
        <p>Built with Python | Pandas | Plotly | Streamlit</p>
        <p>Explore Music. Discover Trends. Understand Data.</p>
        <small>© 2026 Spotify Music Analysis Project</small>
    </div>
    """, unsafe_allow_html=True)
