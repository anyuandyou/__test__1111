"""Discography Archive page — RM's complete solo chronicle."""

from __future__ import annotations

import streamlit as st

from data.catalog import RELEASES, RM_TRACKS, SONIC_LINEAGES
from utils.ui_helpers import (
    get_cover_source,
    get_spotify_link,
    render_rm_track_detail,
)

st.title("RM — The Rap Poet's Archive")
st.caption(
    "From monochrome 3 AM mixtapes to avant-garde jazz-rap: spin the vinyl, "
    "read the margin notes, and trace the echoes to Michael Jackson, Chet Baker, "
    "and the masters."
)

# --- Sidebar Filters ---
with st.sidebar:
    st.markdown("#### Filter the archive")
    release_options = ["all"] + list(RELEASES.keys())
    selected_release_id = st.selectbox(
        "Era / release",
        options=release_options,
        format_func=lambda rid: "All eras (2015–2024)"
        if rid == "all"
        else f"{RELEASES[rid].title} ({RELEASES[rid].year})",
        key="filter_release",
    )

    lineage_options = list(SONIC_LINEAGES.keys())
    selected_lineages = st.pills(
        "Sonic lineage",
        options=lineage_options,
        format_func=lambda lid: SONIC_LINEAGES[lid].name.split("(")[0].strip(),
        selection_mode="multi",
        key="filter_lineages",
    )

    search_query = st.text_input(
        "Search tracks, moods, or features",
        placeholder="e.g. Erykah, funk, rain, 2024...",
        key="filter_search",
    )

# --- Filter Tracks ---
filtered_tracks = []
query_lower = search_query.strip().lower()

for track in RM_TRACKS:
    if selected_release_id != "all" and track.release_id != selected_release_id:
        continue
    if selected_lineages and not any(
        lid in track.lineage_ids for lid in selected_lineages
    ):
        continue
    if query_lower:
        haystack = " ".join(
            [
                track.title,
                track.mood,
                track.poetic_note,
                track.featuring or "",
                " ".join(track.genres),
                str(track.year),
            ]
        ).lower()
        if query_lower not in haystack:
            continue
    filtered_tracks.append(track)

# --- Spotlight / Now Spinning ---
track_lookup = {t.id: t for t in RM_TRACKS}
active_id = st.session_state.get("selected_rm_track_id", "indigo_closer")
active_track = track_lookup.get(active_id, RM_TRACKS[0])

st.html(
    """
    <style>
    @keyframes rm-vinyl-spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    .rm-turntable-heading {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 0.25rem 0 0.5rem 0;
    }
    .rm-vinyl-disc {
        position: relative;
        width: 30px;
        height: 30px;
        border-radius: 50%;
        background:
            radial-gradient(circle at center, #09131B 0 2.5px, #C9A25D 2.5px 7.5px, #1D2E3D 7.5px 8.5px, transparent 8.5px),
            conic-gradient(from 35deg, rgba(226, 238, 252, 0.45) 0deg 28deg, transparent 45deg 180deg, rgba(226, 238, 252, 0.28) 195deg 220deg, transparent 240deg 360deg),
            repeating-radial-gradient(circle at center, #0A1118 0 1.5px, #162330 1.5px 3px);
        border: 1.5px solid #7B96D4;
        box-shadow: 0 0 10px rgba(123, 150, 212, 0.35);
        animation: rm-vinyl-spin 2.8s linear infinite;
        flex-shrink: 0;
    }
    .rm-turntable-title {
        font-family: 'Cormorant Garamond', Georgia, serif;
        font-size: 26px;
        font-weight: 600;
        color: #E6ECF2;
        letter-spacing: 0.01em;
    }
    </style>
    <div class="rm-turntable-heading">
      <div class="rm-vinyl-disc" aria-hidden="true"></div>
      <span class="rm-turntable-title">Now spinning on the turntable</span>
    </div>
    """
)
render_rm_track_detail(active_track)

st.divider()

# --- Discography Grid Grouped by Release ---
st.markdown(f"### :material/album: Complete chronicle ({len(filtered_tracks)} tracks)")

if not filtered_tracks:
    st.info(
        "No tracks match your current filters. Clear a lineage pill or search term to explore the full archive.",
        title="Empty crate",
    )
else:
    grouped: dict[str, list] = {}
    for track in filtered_tracks:
        grouped.setdefault(track.release_id, []).append(track)

    for rel_id, tracks in grouped.items():
        release = RELEASES[rel_id]
        with st.container(border=True):
            if release.cover_filename:
                hdr_art, hdr_meta = st.columns([1, 4], vertical_alignment="center")
                with hdr_art:
                    st.image(
                        get_cover_source(release.cover_filename),
                        width="stretch",
                        alt=f"{release.title} cover art",
                    )
            else:
                hdr_meta = st.container()
            with hdr_meta:
                st.subheader(f"{release.title} ({release.year})")
                st.caption(f"{release.release_type} · {release.poetic_epigraph}")
                st.write(release.liner_note)
                if release.spotify_album_url:
                    st.link_button(
                        f"Open {release.title} on Spotify",
                        release.spotify_album_url,
                        icon=":material/open_in_new:",
                    )

            st.divider()
            cols = st.columns(2)
            for idx, track in enumerate(tracks):
                with cols[idx % 2]:
                    with st.container(border=True):
                        top_row = st.columns([3, 1], vertical_alignment="center")
                        with top_row[0]:
                            st.markdown(f"**{track.track_number:02d}. {track.title}**")
                            st.caption(
                                f"{track.duration} · {track.mood} · {', '.join(track.genres[:2])}"
                            )
                        with top_row[1]:
                            if track.id == active_track.id:
                                st.badge("Spinning", color="blue")

                        st.write(track.poetic_note)

                        with st.container(horizontal=True, key=f"actions_{track.id}"):
                            if st.button(
                                "",
                                key=f"spin_{track.id}",
                                icon=":material/play_circle:",
                                help="Spin & explore",
                            ):
                                st.session_state["selected_rm_track_id"] = track.id
                                st.rerun()
                            spotify_url, _ = get_spotify_link(
                                cache_key=f"rm:{track.id}",
                                raw_url=track.spotify_url,
                                search_query=f"RM {track.title}",
                            )
                            st.link_button(
                                "",
                                spotify_url,
                                icon=":material/open_in_new:",
                                help="Open on Spotify",
                            )
