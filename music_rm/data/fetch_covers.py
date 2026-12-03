"""Fetch and cache real album cover art and verified audio preview / Spotify oEmbed metadata."""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data.catalog import ECHO_TRACKS, RELEASES, RM_TRACKS  # noqa: E402

COVERS_DIR = PROJECT_ROOT / "assets" / "covers"
MEDIA_CACHE_PATH = PROJECT_ROOT / "data" / "media_cache.json"


def fetch_itunes_metadata(query: str, entity: str = "song") -> dict[str, str]:
    """Query the public iTunes Search API for artwork and 30s preview URL."""
    params = urllib.parse.urlencode({"term": query, "entity": entity, "limit": 3})
    url = f"https://itunes.apple.com/search?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = data.get("results", [])
        if not results and entity == "album":
            return fetch_itunes_metadata(query, entity="song")
        if not results:
            return {}
        top = results[0]
        art_url = top.get("artworkUrl100", "").replace("100x100bb", "600x600bb")
        preview_url = top.get("previewUrl", "")
        return {"art_url": art_url, "preview_url": preview_url}
    except Exception as exc:  # noqa: BLE001
        print(f"  [warn] iTunes lookup failed for '{query}': {exc}")
        return {}


def verify_spotify_oembed(spotify_url: str | None) -> bool:
    """Return True if Spotify oEmbed recognizes the given URL."""
    if not spotify_url or "open.spotify.com/" not in spotify_url:
        return False
    encoded = urllib.parse.quote(spotify_url, safe="")
    oembed_url = f"https://open.spotify.com/oembed?url={encoded}"
    try:
        out = subprocess.check_output(
            ["curl.exe", "-s", "--max-time", "6", oembed_url],
            text=True,
        )
        data = json.loads(out)
        return bool(data.get("title"))
    except Exception:  # noqa: BLE001
        return False


def download_image(url: str, dest: Path) -> bool:
    """Download an image URL to dest."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            dest.write_bytes(resp.read())
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"  [warn] Download failed for {url}: {exc}")
        return False


def main() -> None:
    """Download album covers and build verified media_cache.json."""
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    targets: dict[str, str] = {}
    for rel in RELEASES.values():
        if rel.cover_filename:
            targets[rel.cover_filename] = rel.itunes_query
    for echo in ECHO_TRACKS.values():
        targets[echo.cover_filename] = echo.itunes_query

    print(f"Checking {len(targets)} album covers in {COVERS_DIR}...")
    for filename, query in targets.items():
        dest = COVERS_DIR / filename
        if dest.exists() and dest.stat().st_size > 1000:
            continue
        meta = fetch_itunes_metadata(query, entity="album")
        if meta.get("art_url") and download_image(meta["art_url"], dest):
            print(f"  [ok] {filename}")

    cache: dict[str, dict[str, object]] = {}

    for rel in RELEASES.values():
        if rel.spotify_album_url:
            cache[f"release:{rel.id}"] = {
                "spotify_verified": verify_spotify_oembed(rel.spotify_album_url),
            }

    print("Verifying track previews & Spotify links...")
    for track in RM_TRACKS:
        clean_title = track.title.split("(")[0].strip()
        meta = fetch_itunes_metadata(f"RM {clean_title}", entity="song")
        if not meta.get("preview_url") and track.release_id == "bts_solos":
            meta = fetch_itunes_metadata(f"BTS {clean_title}", entity="song")
        verified = verify_spotify_oembed(track.spotify_url)
        cache[f"rm:{track.id}"] = {
            "preview_url": meta.get("preview_url", ""),
            "spotify_verified": verified,
        }

    for echo in ECHO_TRACKS.values():
        clean_title = echo.title.split("(")[0].strip()
        meta = fetch_itunes_metadata(f"{echo.artist} {clean_title}", entity="song")
        verified = verify_spotify_oembed(echo.spotify_url)
        cache[f"echo:{echo.id}"] = {
            "preview_url": meta.get("preview_url", ""),
            "spotify_verified": verified,
        }

    MEDIA_CACHE_PATH.write_text(json.dumps(cache, indent=2), encoding="utf-8")
    verified_count = sum(1 for v in cache.values() if v.get("spotify_verified"))
    preview_count = sum(1 for v in cache.values() if v.get("preview_url"))
    print(f"Saved {MEDIA_CACHE_PATH}: {verified_count} verified Spotify URLs, {preview_count} audio previews.")


if __name__ == "__main__":
    main()
