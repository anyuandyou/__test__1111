"""Shared UI helpers, media resolution, and card renderers for RM's archive."""

from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

import streamlit as st

from data.catalog import ECHO_TRACKS, RELEASES, EchoTrack, RMTrack

PROJECT_ROOT = Path(__file__).resolve().parents[1]
COVERS_DIR = PROJECT_ROOT / "assets" / "covers"
MEDIA_CACHE_PATH = PROJECT_ROOT / "data" / "media_cache.json"

VINYL_FALLBACK_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <rect width="400" height="400" fill="#0F1822"/>
  <circle cx="200" cy="200" r="168" fill="#080E14" stroke="#1D2C3C" stroke-width="3"/>
  <circle cx="200" cy="200" r="132" fill="none" stroke="#152230" stroke-width="1.5"/>
  <circle cx="200" cy="200" r="96" fill="none" stroke="#152230" stroke-width="1.5"/>
  <circle cx="200" cy="200" r="56" fill="#7B96D4"/>
  <circle cx="200" cy="200" r="12" fill="#080E14"/>
</svg>
""".strip()


@st.cache_data(ttl=3600)
def load_media_cache() -> dict[str, dict[str, object]]:
    """Load cached iTunes preview URLs and Spotify oEmbed verification flags."""
    if not MEDIA_CACHE_PATH.exists():
        return {}
    try:
        return json.loads(MEDIA_CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def get_cover_source(filename: str) -> str:
    """Return local cover path if cached, else an inline vinyl SVG fallback."""
    path = COVERS_DIR / filename
    if path.exists() and path.stat().st_size > 1000:
        return str(path)
    return VINYL_FALLBACK_SVG


def get_spotify_link(
    *,
    cache_key: str,
    raw_url: str | None,
    search_query: str,
) -> tuple[str, bool]:
    """Return (resolved_spotify_url, is_direct_verified_track)."""
    cache = load_media_cache()
    entry = cache.get(cache_key, {})
    if raw_url and entry.get("spotify_verified"):
        return raw_url, True
    encoded = urllib.parse.quote(search_query)
    return f"https://open.spotify.com/search/{encoded}", False


def get_preview_url(cache_key: str) -> str:
    """Return cached 30s audio preview URL if available."""
    cache = load_media_cache()
    val = cache.get(cache_key, {}).get("preview_url", "")
    return str(val) if val else ""


def render_inline_player(
    *,
    cache_key: str,
    spotify_track_id: str | None,
    spotify_url: str | None,
    title: str,
    artist: str,
) -> None:
    """Render verified Spotify Embed player and/or 30s audio preview."""
    resolved_url, is_verified = get_spotify_link(
        cache_key=cache_key,
        raw_url=spotify_url,
        search_query=f"{title} {artist}",
    )
    if is_verified and spotify_track_id:
        embed_url = (
            f"https://open.spotify.com/embed/track/{spotify_track_id}"
            "?utm_source=generator&theme=0"
        )
        st.iframe(
            embed_url,
            width="stretch",
            height=152,
            alt=f"Spotify player for {title} by {artist}",
        )
    else:
        preview_url = get_preview_url(cache_key)
        if preview_url:
            st.caption(":material/headphones: 30-second audio preview")
            st.audio(preview_url)
        else:
            st.caption(
                ":material/info: Inline preview unavailable; open directly on Spotify."
            )

    st.link_button(
        "Open on Spotify",
        resolved_url,
        icon=":material/open_in_new:",
        width="stretch",
    )


def render_echo_card(echo: EchoTrack) -> None:
    """Render a compact card for an extended genre recommendation (MJ, Jazz, etc.)."""
    with st.container(border=True):
        col_art, col_info = st.columns([1, 2.6], vertical_alignment="top")
        with col_art:
            st.image(
                get_cover_source(echo.cover_filename),
                width="stretch",
                alt=f"{echo.album} cover art",
            )
        with col_info:
            st.markdown(f"**{echo.title}**")
            st.caption(f"{echo.artist} · *{echo.album}* ({echo.year})")
            st.caption(" · ".join(echo.genres))
            st.write(echo.connection_note)

            resolved_url, _ = get_spotify_link(
                cache_key=f"echo:{echo.id}",
                raw_url=echo.spotify_url,
                search_query=f"{echo.title} {echo.artist}",
            )
            preview_url = get_preview_url(f"echo:{echo.id}")
            if preview_url:
                st.audio(preview_url)
            st.link_button(
                "Listen on Spotify",
                resolved_url,
                icon=":material/graphic_eq:",
                width="stretch",
            )


def render_rm_track_detail(track: RMTrack) -> None:
    """Render the expanded Rap Poet liner notes, Spotify player, and Sonic Echoes."""
    release = RELEASES[track.release_id]
    with st.container(border=True):
        if release.cover_filename:
            col_art, col_body = st.columns([1, 2.2], vertical_alignment="top")
            with col_art:
                st.image(
                    get_cover_source(release.cover_filename),
                    width="stretch",
                    alt=f"{release.title} album cover",
                )
                st.caption(f"{release.title} ({track.year}) · {track.duration}")
                if track.availability_note:
                    st.caption(f":material/history_edu: {track.availability_note}")
        else:
            col_body = st.container()
            st.caption(f"{release.title} ({track.year}) · {track.duration}")

        with col_body:
            subtitle = f"feat. {track.featuring} · " if track.featuring else ""
            st.subheader(track.title)
            st.caption(f"{subtitle}Mood: {track.mood} · {' / '.join(track.genres)}")
            st.markdown(f"> *{track.poetic_note}*")
            render_inline_player(
                cache_key=f"rm:{track.id}",
                spotify_track_id=track.spotify_track_id,
                spotify_url=track.spotify_url,
                title=track.title,
                artist="RM",
            )

        if track.echo_ids:
            st.divider()
            st.markdown("##### :material/explore: Sonic Echoes — Similar Style & Lineage")
            st.caption(
                "Extend from this track's groove and poetry into Jazz, Soul/Funk, and Hip-Hop classics."
            )
            echo_cols = st.columns(min(len(track.echo_ids), 2))
            for idx, echo_id in enumerate(track.echo_ids):
                echo = ECHO_TRACKS.get(echo_id)
                if echo:
                    with echo_cols[idx % len(echo_cols)]:
                        render_echo_card(echo)
