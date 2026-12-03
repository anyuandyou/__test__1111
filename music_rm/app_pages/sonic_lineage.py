"""Sonic Lineage & Echoes page — explore genre kinship from RM to Jazz, MJ, and Hip-Hop."""

from __future__ import annotations

import streamlit as st

from data.catalog import ECHO_TRACKS, RELEASES, RM_TRACKS, SONIC_LINEAGES
from utils.ui_helpers import (
    get_cover_source,
    get_spotify_link,
    render_echo_card,
)

st.title("Sonic Lineage & Echoes")
st.caption(
    "Every poet writes inside a lineage. Select a musical tradition to trace "
    "how RM's sound dialogues with Michael Jackson, cool jazz trumpets, "
    "and 90s boom-bap."
)

lineage_ids = list(SONIC_LINEAGES.keys())
selected_lineage_id = st.segmented_control(
    "Choose a sonic tradition",
    options=lineage_ids,
    default=lineage_ids[1],  # Default to Soul, Funk & Groove (featuring Michael Jackson)
    format_func=lambda lid: SONIC_LINEAGES[lid].name.split("(")[0].strip(),
    key="lineage_selector",
)

if not selected_lineage_id:
    selected_lineage_id = lineage_ids[0]

lineage = SONIC_LINEAGES[selected_lineage_id]

with st.container(border=True):
    st.subheader(lineage.name)
    st.caption(lineage.subtitle)
    st.markdown(f"> *{lineage.poetic_quote}*")
    st.write(lineage.description)

st.divider()

# --- RM Tracks in this Lineage ---
matching_rm = [t for t in RM_TRACKS if selected_lineage_id in t.lineage_ids]
st.markdown(f"### :material/mic_external_on: RM chapters in this tradition ({len(matching_rm)})")

rm_cols = st.columns(2)
for idx, track in enumerate(matching_rm):
    release = RELEASES[track.release_id]
    with rm_cols[idx % 2]:
        with st.container(border=True):
            if release.cover_filename:
                c_art, c_txt = st.columns([1, 2.8], vertical_alignment="top")
                with c_art:
                    st.image(
                        get_cover_source(release.cover_filename),
                        width="stretch",
                        alt=f"{release.title} cover art",
                    )
            else:
                c_txt = st.container()
            with c_txt:
                st.markdown(f"**{track.title}**")
                st.caption(f"{release.title} ({track.year}) · {' / '.join(track.genres)}")
                st.write(track.poetic_note)
                spotify_url, _ = get_spotify_link(
                    cache_key=f"rm:{track.id}",
                    raw_url=track.spotify_url,
                    search_query=f"RM {track.title}",
                )
                st.link_button(
                    "Open on Spotify",
                    spotify_url,
                    icon=":material/open_in_new:",
                    width="stretch",
                )

st.divider()

# --- Echo Tracks (Michael Jackson, Jazz Masters, Hip-Hop Icons) ---
matching_echoes = [
    e for e in ECHO_TRACKS.values() if e.lineage_id == selected_lineage_id
]
st.markdown(
    f"### :material/library_music: Kindred tracks & influences ({len(matching_echoes)})"
)

echo_cols = st.columns(2)
for idx, echo in enumerate(matching_echoes):
    with echo_cols[idx % 2]:
        render_echo_card(echo)
