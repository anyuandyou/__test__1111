"""Generate a self-contained single-file HTML version of RM's Midnight Gallery."""

from __future__ import annotations

import base64
import json
import sys
import urllib.parse
from dataclasses import asdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from data.catalog import ECHO_TRACKS, RELEASES, RM_TRACKS, SONIC_LINEAGES  # noqa: E402

COVERS_DIR = PROJECT_ROOT / "assets" / "covers"
MEDIA_CACHE_PATH = PROJECT_ROOT / "data" / "media_cache.json"
OUTPUT_HTML = PROJECT_ROOT / "rm_midnight_gallery.html"


def encode_covers() -> dict[str, str]:
    """Encode all cached cover images as base64 data URIs."""
    encoded: dict[str, str] = {}
    for img_path in sorted(COVERS_DIR.glob("*.jpg")):
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        encoded[img_path.name] = f"data:image/jpeg;base64,{b64}"
    return encoded


def load_media_cache() -> dict[str, dict[str, object]]:
    """Load media_cache.json if present."""
    if not MEDIA_CACHE_PATH.exists():
        return {}
    return json.loads(MEDIA_CACHE_PATH.read_text(encoding="utf-8"))


def build_payload() -> dict[str, object]:
    """Serialize all catalog data, covers, and verified links for the HTML app."""
    cache = load_media_cache()

    releases = {k: asdict(v) for k, v in RELEASES.items()}
    lineages = {k: asdict(v) for k, v in SONIC_LINEAGES.items()}

    tracks = []
    for t in RM_TRACKS:
        d = asdict(t)
        c_entry = cache.get(f"rm:{t.id}", {})
        verified = bool(c_entry.get("spotify_verified"))
        d["spotify_verified"] = verified
        d["preview_url"] = c_entry.get("preview_url", "")
        if verified and t.spotify_url:
            d["resolved_spotify_url"] = t.spotify_url
        else:
            q = urllib.parse.quote(f"RM {t.title}")
            d["resolved_spotify_url"] = f"https://open.spotify.com/search/{q}"
        tracks.append(d)

    echoes = {}
    for k, e in ECHO_TRACKS.items():
        d = asdict(e)
        c_entry = cache.get(f"echo:{e.id}", {})
        verified = bool(c_entry.get("spotify_verified"))
        d["spotify_verified"] = verified
        d["preview_url"] = c_entry.get("preview_url", "")
        if verified and e.spotify_url:
            d["resolved_spotify_url"] = e.spotify_url
        else:
            q = urllib.parse.quote(f"{e.title} {e.artist}")
            d["resolved_spotify_url"] = f"https://open.spotify.com/search/{q}"
        echoes[k] = d

    return {
        "releases": releases,
        "lineages": lineages,
        "tracks": tracks,
        "echoes": echoes,
        "covers": encode_covers(),
        "defaultTrackId": "indigo_closer",
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RM — The Rap Poet's Archive</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20,400,0,0" rel="stylesheet" />
  <style>
    :root {
      --bg-base: #09131B;
      --bg-card: rgba(15, 28, 38, 0.88);
      --bg-sidebar: linear-gradient(180deg, #060D14 0%, #0A1621 60%, #0D1B27 100%);
      --text-main: #E6ECF2;
      --text-muted: #98A9BA;
      --accent-indigo: #7B96D4;
      --accent-link: #A5BCE8;
      --accent-brass: #C9A25D;
      --border: #1C2E3D;
      --radius: 8px;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 15px;
      line-height: 1.6;
      color: var(--text-main);
      background-color: var(--bg-base);
      background-image:
        linear-gradient(108deg, transparent 42%, rgba(226, 236, 248, 0.06) 49%, rgba(232, 242, 255, 0.18) 54%, rgba(210, 226, 246, 0.07) 59%, transparent 66%),
        radial-gradient(ellipse 46% 68% at 64% 12%, rgba(226, 238, 252, 0.24) 0%, rgba(165, 192, 232, 0.11) 36%, transparent 72%),
        radial-gradient(ellipse 58% 55% at 15% 88%, rgba(64, 96, 158, 0.16) 0%, transparent 68%),
        linear-gradient(165deg, #071018 0%, #09151F 50%, #0D1C28 100%);
      background-attachment: fixed;
    }

    .app-shell {
      display: grid;
      grid-template-columns: 290px 1fr;
      min-height: 100vh;
    }

    .sidebar {
      background: var(--bg-sidebar);
      border-right: 1px solid var(--border);
      padding: 28px 22px;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
    }

    .main {
      padding: 36px 48px 72px;
      max-width: 1220px;
      width: 100%;
      margin: 0 auto;
    }

    h1, h2, h3 {
      font-family: 'Cormorant Garamond', Georgia, serif;
      margin: 0 0 0.4rem;
      line-height: 1.2;
    }

    h1 {
      font-size: 40px;
      font-weight: 700;
      color: var(--accent-brass);
    }

    h2 { font-size: 28px; font-weight: 600; color: var(--text-main); }
    h3 { font-size: 22px; font-weight: 600; color: var(--text-main); }

    .caption {
      font-size: 13px;
      color: var(--text-muted);
      margin: 0 0 12px;
    }

    .mono {
      font-family: 'JetBrains Mono', monospace;
      font-size: 12px;
    }

    .divider {
      border: 0;
      border-top: 1px solid var(--border);
      margin: 22px 0;
    }

    .nav-btn {
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
      padding: 10px 12px;
      margin-bottom: 8px;
      border-radius: 6px;
      border: 1px solid transparent;
      background: transparent;
      color: var(--text-main);
      font-family: inherit;
      font-size: 14px;
      font-weight: 500;
      cursor: pointer;
      text-align: left;
      transition: all 0.15s ease;
    }

    .nav-btn:hover {
      background: rgba(123, 150, 212, 0.1);
      border-color: var(--border);
    }

    .nav-btn.active {
      background: rgba(123, 150, 212, 0.18);
      border-color: rgba(123, 150, 212, 0.45);
      color: #FFFFFF;
    }

    .ms {
      font-family: 'Material Symbols Rounded';
      font-size: 19px;
      line-height: 1;
      vertical-align: middle;
    }

    label.field-label {
      display: block;
      font-size: 12px;
      color: var(--text-muted);
      margin: 14px 0 6px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    select, input[type="text"] {
      width: 100%;
      padding: 9px 11px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: #13222E;
      color: var(--text-main);
      font-family: inherit;
      font-size: 13.5px;
      outline: none;
    }

    select:focus, input[type="text"]:focus {
      border-color: var(--accent-indigo);
    }

    .pill-group {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 6px;
    }

    .pill {
      padding: 5px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: #13222E;
      color: var(--text-muted);
      font-size: 12px;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .pill.active {
      background: rgba(123, 150, 212, 0.24);
      border-color: var(--accent-indigo);
      color: var(--text-main);
    }

    .card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      backdrop-filter: blur(8px);
    }

    .turntable-heading {
      display: flex;
      align-items: center;
      gap: 12px;
      margin: 18px 0 12px;
    }

    @keyframes rm-vinyl-spin {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }

    .vinyl-disc {
      width: 30px;
      height: 30px;
      border-radius: 50%;
      background:
        radial-gradient(circle at center, #09131B 0 2.5px, #C9A25D 2.5px 7.5px, #1D2E3D 7.5px 8.5px, transparent 8.5px),
        conic-gradient(from 35deg, rgba(226, 238, 252, 0.45) 0deg 28deg, transparent 45deg 180deg, rgba(226, 238, 252, 0.28) 195deg 220deg, transparent 240deg 360deg),
        repeating-radial-gradient(circle at center, #0A1118 0 1.5px, #162330 1.5px 3px);
      border: 1.5px solid var(--accent-indigo);
      box-shadow: 0 0 10px rgba(123, 150, 212, 0.35);
      animation: rm-vinyl-spin 2.8s linear infinite;
      flex-shrink: 0;
    }

    .spotlight-grid {
      display: grid;
      grid-template-columns: 240px 1fr;
      gap: 24px;
      align-items: start;
    }

    .spotlight-grid.no-cover {
      grid-template-columns: 1fr;
    }

    .cover-img {
      width: 100%;
      aspect-ratio: 1 / 1;
      object-fit: cover;
      border-radius: 6px;
      border: 1px solid var(--border);
      display: block;
    }

    blockquote {
      margin: 10px 0 14px;
      padding: 8px 14px;
      border-left: 3px solid var(--accent-indigo);
      background: rgba(123, 150, 212, 0.08);
      border-radius: 0 6px 6px 0;
      font-style: italic;
      color: var(--text-main);
    }

    .btn-link {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 8px 14px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: #13222E;
      color: var(--accent-link);
      text-decoration: none;
      font-size: 13.5px;
      font-weight: 500;
      transition: all 0.15s ease;
    }

    .btn-link:hover {
      border-color: var(--accent-indigo);
      background: rgba(123, 150, 212, 0.16);
    }

    .btn-link.full { width: 100%; margin-top: 8px; }

    .echo-grid, .track-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-top: 12px;
    }

    .echo-card-inner {
      display: grid;
      grid-template-columns: 92px 1fr;
      gap: 14px;
      align-items: start;
    }

    .release-block { margin-bottom: 22px; }

    .release-header {
      display: grid;
      grid-template-columns: 150px 1fr;
      gap: 22px;
      align-items: center;
    }

    .release-header.no-cover {
      grid-template-columns: 1fr;
    }

    .track-card-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
    }

    .badge-spinning {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
      background: rgba(123, 150, 212, 0.22);
      color: var(--accent-link);
      border: 1px solid rgba(123, 150, 212, 0.45);
      white-space: nowrap;
    }

    .icon-actions {
      display: flex;
      gap: 8px;
      margin-top: 12px;
    }

    .icon-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 38px;
      height: 36px;
      border-radius: 4px;
      border: 1px solid rgba(201, 162, 93, 0.45);
      background: rgba(15, 28, 38, 0.7);
      color: var(--accent-brass);
      text-decoration: none;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .icon-btn:hover {
      border-color: var(--accent-brass);
      background: rgba(201, 162, 93, 0.14);
      color: #E2BE79;
    }

    audio {
      width: 100%;
      height: 36px;
      margin-top: 6px;
    }

    iframe.spotify-embed {
      width: 100%;
      height: 152px;
      border: 0;
      border-radius: 8px;
      margin-top: 4px;
    }

    .seg-control {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin: 16px 0 20px;
    }

    .seg-btn {
      padding: 8px 14px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: #13222E;
      color: var(--text-muted);
      font-family: inherit;
      font-size: 13.5px;
      cursor: pointer;
      transition: all 0.15s ease;
    }

    .seg-btn.active {
      background: rgba(123, 150, 212, 0.24);
      border-color: var(--accent-indigo);
      color: #FFFFFF;
    }

    @media (max-width: 960px) {
      .app-shell { grid-template-columns: 1fr; }
      .sidebar { position: static; height: auto; border-right: 0; border-bottom: 1px solid var(--border); }
      .main { padding: 24px 18px 56px; }
      .spotlight-grid, .release-header, .echo-grid, .track-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <aside class="sidebar">
      <h3><span class="ms">album</span> RM · Midnight Gallery</h3>
      <p class="caption">
        <em>"The last archive of my twenties — blue like denim, vast like sky."</em>
        — A midnight gallery of RM's solo chronicle and sonic kinship.
      </p>
      <hr class="divider" />

      <button class="nav-btn active" data-page="discography" id="nav-discography">
        <span class="ms">library_music</span> Discography archive
      </button>
      <button class="nav-btn" data-page="lineage" id="nav-lineage">
        <span class="ms">explore</span> Sonic lineage &amp; echoes
      </button>

      <div id="sidebar-filters">
        <hr class="divider" />
        <h4 style="margin:0 0 8px; font-size:14px;">Filter the archive</h4>
        <label class="field-label" for="filter-release">Era / release</label>
        <select id="filter-release"></select>

        <label class="field-label">Sonic lineage</label>
        <div class="pill-group" id="filter-lineages"></div>

        <label class="field-label" for="filter-search">Search tracks, moods, or features</label>
        <input type="text" id="filter-search" placeholder="e.g. Erykah, funk, rain, 2024..." />
      </div>
    </aside>

    <main class="main" id="app-main"></main>
  </div>

  <script>
    const DATA = __PAYLOAD_JSON__;

    const state = {
      page: "discography",
      selectedTrackId: DATA.defaultTrackId,
      filterRelease: "all",
      filterLineages: new Set(),
      searchQuery: "",
      selectedLineagePageId: "soul_funk",
    };

    function esc(str) {
      return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function coverSrc(filename) {
      return filename && DATA.covers[filename] ? DATA.covers[filename] : "";
    }

    function renderEchoCard(echo) {
      const img = coverSrc(echo.cover_filename);
      return `
        <div class="card">
          <div class="echo-card-inner">
            ${img ? `<img class="cover-img" src="${img}" alt="${esc(echo.album)} cover art" />` : ""}
            <div>
              <strong>${esc(echo.title)}</strong>
              <p class="caption">${esc(echo.artist)} · <em>${esc(echo.album)}</em> (${echo.year})<br/>${esc(echo.genres.join(" · "))}</p>
              <p style="margin:0 0 8px; font-size:14px;">${esc(echo.connection_note)}</p>
              ${echo.preview_url ? `<audio controls preload="none" src="${esc(echo.preview_url)}"></audio>` : ""}
              <a class="btn-link full" href="${esc(echo.resolved_spotify_url)}" target="_blank" rel="noopener noreferrer">
                <span class="ms">graphic_eq</span> Listen on Spotify
              </a>
            </div>
          </div>
        </div>
      `;
    }

    function renderSpotlight(track) {
      const rel = DATA.releases[track.release_id];
      const img = coverSrc(rel.cover_filename);
      const feat = track.featuring ? `feat. ${esc(track.featuring)} · ` : "";
      const playerHtml = track.spotify_verified && track.spotify_track_id
        ? `<iframe class="spotify-embed" src="https://open.spotify.com/embed/track/${esc(track.spotify_track_id)}?utm_source=generator&theme=0" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy" title="Spotify player for ${esc(track.title)}"></iframe>`
        : (track.preview_url
            ? `<p class="caption" style="margin-bottom:4px;"><span class="ms" style="font-size:15px;">headphones</span> 30-second audio preview</p><audio controls preload="none" src="${esc(track.preview_url)}"></audio>`
            : `<p class="caption">Inline preview unavailable; open directly on Spotify.</p>`);

      const echoesHtml = (track.echo_ids || [])
        .map((id) => DATA.echoes[id])
        .filter(Boolean)
        .map(renderEchoCard)
        .join("");

      return `
        <div class="turntable-heading">
          <div class="vinyl-disc" aria-hidden="true"></div>
          <h2 style="margin:0;">Now spinning on the turntable</h2>
        </div>
        <div class="card">
          <div class="spotlight-grid ${img ? "" : "no-cover"}">
            ${img ? `
              <div>
                <img class="cover-img" src="${img}" alt="${esc(rel.title)} album cover" />
                <p class="caption mono" style="margin-top:8px;">${esc(rel.title)} (${track.year}) · ${esc(track.duration)}</p>
                ${track.availability_note ? `<p class="caption">${esc(track.availability_note)}</p>` : ""}
              </div>` : ""}
            <div>
              ${!img ? `<p class="caption mono">${esc(rel.title)} (${track.year}) · ${esc(track.duration)}</p>` : ""}
              <h2 style="margin-bottom:4px;">${esc(track.title)}</h2>
              <p class="caption">${feat}Mood: ${esc(track.mood)} · ${esc(track.genres.join(" / "))}</p>
              <blockquote>${esc(track.poetic_note)}</blockquote>
              ${playerHtml}
              <a class="btn-link full" href="${esc(track.resolved_spotify_url)}" target="_blank" rel="noopener noreferrer">
                <span class="ms">open_in_new</span> Open on Spotify
              </a>
            </div>
          </div>
          ${echoesHtml ? `
            <hr class="divider" />
            <h3><span class="ms">explore</span> Sonic Echoes — Similar Style &amp; Lineage</h3>
            <p class="caption">Extend from this track's groove and poetry into Jazz, Soul/Funk, and Hip-Hop classics.</p>
            <div class="echo-grid">${echoesHtml}</div>
          ` : ""}
        </div>
      `;
    }

    function renderDiscographyPage() {
      const q = state.searchQuery.trim().toLowerCase();
      const filtered = DATA.tracks.filter((t) => {
        if (state.filterRelease !== "all" && t.release_id !== state.filterRelease) return false;
        if (state.filterLineages.size > 0 && !t.lineage_ids.some((id) => state.filterLineages.has(id))) return false;
        if (q) {
          const hay = [t.title, t.mood, t.poetic_note, t.featuring || "", ...t.genres, String(t.year)].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      const activeTrack = DATA.tracks.find((t) => t.id === state.selectedTrackId) || DATA.tracks[0];
      const grouped = {};
      filtered.forEach((t) => {
        (grouped[t.release_id] ||= []).push(t);
      });

      const groupsHtml = Object.entries(grouped).map(([relId, tracks]) => {
        const rel = DATA.releases[relId];
        const img = coverSrc(rel.cover_filename);
        const cardsHtml = tracks.map((t) => `
          <div class="card">
            <div class="track-card-top">
              <div>
                <strong>${String(t.track_number).padStart(2, "0")}. ${esc(t.title)}</strong>
                <p class="caption" style="margin:2px 0 8px;">${esc(t.duration)} · ${esc(t.mood)} · ${esc(t.genres.slice(0, 2).join(", "))}</p>
              </div>
              ${t.id === activeTrack.id ? `<span class="badge-spinning">Spinning</span>` : ""}
            </div>
            <p style="margin:0; font-size:14px;">${esc(t.poetic_note)}</p>
            <div class="icon-actions">
              <button class="icon-btn spin-trigger" data-track-id="${esc(t.id)}" title="Spin &amp; explore" aria-label="Spin &amp; explore">
                <span class="ms">play_circle</span>
              </button>
              <a class="icon-btn" href="${esc(t.resolved_spotify_url)}" target="_blank" rel="noopener noreferrer" title="Open on Spotify" aria-label="Open on Spotify">
                <span class="ms">open_in_new</span>
              </a>
            </div>
          </div>
        `).join("");

        return `
          <div class="card release-block">
            <div class="release-header ${img ? "" : "no-cover"}">
              ${img ? `<img class="cover-img" src="${img}" alt="${esc(rel.title)} cover art" />` : ""}
              <div>
                <h2>${esc(rel.title)} (${rel.year})</h2>
                <p class="caption">${esc(rel.release_type)} · ${esc(rel.poetic_epigraph)}</p>
                <p style="margin:0 0 10px;">${esc(rel.liner_note)}</p>
                ${rel.spotify_album_url ? `
                  <a class="btn-link" href="${esc(rel.spotify_album_url)}" target="_blank" rel="noopener noreferrer">
                    <span class="ms">open_in_new</span> Open ${esc(rel.title)} on Spotify
                  </a>` : ""}
              </div>
            </div>
            <hr class="divider" />
            <div class="track-grid">${cardsHtml}</div>
          </div>
        `;
      }).join("");

      return `
        <h1>RM — The Rap Poet's Archive</h1>
        <p class="caption">From monochrome 3 AM mixtapes to avant-garde jazz-rap: spin the vinyl, read the margin notes, and trace the echoes to Michael Jackson, Chet Baker, and the masters.</p>
        ${renderSpotlight(activeTrack)}
        <hr class="divider" />
        <h3><span class="ms">album</span> Complete chronicle (${filtered.length} tracks)</h3>
        ${filtered.length ? groupsHtml : `<div class="card"><p>No tracks match your current filters.</p></div>`}
      `;
    }

    function renderLineagePage() {
      const lineageList = Object.values(DATA.lineages);
      const current = DATA.lineages[state.selectedLineagePageId] || lineageList[0];

      const segHtml = lineageList.map((l) => `
        <button class="seg-btn ${l.id === current.id ? "active" : ""}" data-lineage-id="${esc(l.id)}">
          ${esc(l.name.split("(")[0].trim())}
        </button>
      `).join("");

      const rmMatches = DATA.tracks.filter((t) => t.lineage_ids.includes(current.id));
      const rmHtml = rmMatches.map((t) => {
        const rel = DATA.releases[t.release_id];
        const img = coverSrc(rel.cover_filename);
        return `
          <div class="card">
            <div class="echo-card-inner" style="${img ? "" : "grid-template-columns:1fr;"}">
              ${img ? `<img class="cover-img" src="${img}" alt="${esc(rel.title)} cover art" />` : ""}
              <div>
                <strong>${esc(t.title)}</strong>
                <p class="caption">${esc(rel.title)} (${t.year}) · ${esc(t.genres.join(" / "))}</p>
                <p style="margin:0 0 10px; font-size:14px;">${esc(t.poetic_note)}</p>
                <a class="btn-link full" href="${esc(t.resolved_spotify_url)}" target="_blank" rel="noopener noreferrer">
                  <span class="ms">open_in_new</span> Open on Spotify
                </a>
              </div>
            </div>
          </div>
        `;
      }).join("");

      const echoMatches = Object.values(DATA.echoes).filter((e) => e.lineage_id === current.id);
      const echoHtml = echoMatches.map(renderEchoCard).join("");

      return `
        <h1>Sonic Lineage &amp; Echoes</h1>
        <p class="caption">Every poet writes inside a lineage. Select a musical tradition to trace how RM's sound dialogues with Michael Jackson, cool jazz trumpets, and 90s boom-bap.</p>
        <div class="seg-control">${segHtml}</div>
        <div class="card">
          <h2>${esc(current.name)}</h2>
          <p class="caption">${esc(current.subtitle)}</p>
          <blockquote>${esc(current.poetic_quote)}</blockquote>
          <p style="margin:0;">${esc(current.description)}</p>
        </div>
        <hr class="divider" />
        <h3><span class="ms">mic_external_on</span> RM chapters in this tradition (${rmMatches.length})</h3>
        <div class="track-grid">${rmHtml}</div>
        <hr class="divider" />
        <h3><span class="ms">library_music</span> Kindred tracks &amp; influences (${echoMatches.length})</h3>
        <div class="echo-grid">${echoHtml}</div>
      `;
    }

    function initFilters() {
      const sel = document.getElementById("filter-release");
      sel.innerHTML = `<option value="all">All eras (2015–2024)</option>` +
        Object.values(DATA.releases).map((r) => `<option value="${esc(r.id)}">${esc(r.title)} (${r.year})</option>`).join("");
      sel.addEventListener("change", (e) => {
        state.filterRelease = e.target.value;
        render();
      });

      const pillBox = document.getElementById("filter-lineages");
      pillBox.innerHTML = Object.values(DATA.lineages).map((l) =>
        `<button class="pill" data-lid="${esc(l.id)}">${esc(l.name.split("(")[0].trim())}</button>`
      ).join("");
      pillBox.addEventListener("click", (e) => {
        const btn = e.target.closest(".pill");
        if (!btn) return;
        const lid = btn.dataset.lid;
        if (state.filterLineages.has(lid)) {
          state.filterLineages.delete(lid);
          btn.classList.remove("active");
        } else {
          state.filterLineages.add(lid);
          btn.classList.add("active");
        }
        render();
      });

      document.getElementById("filter-search").addEventListener("input", (e) => {
        state.searchQuery = e.target.value;
        render();
      });
    }

    function render() {
      const main = document.getElementById("app-main");
      const filtersEl = document.getElementById("sidebar-filters");
      filtersEl.style.display = state.page === "discography" ? "block" : "none";

      document.querySelectorAll(".nav-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.page === state.page);
      });

      main.innerHTML = state.page === "discography" ? renderDiscographyPage() : renderLineagePage();

      main.querySelectorAll(".spin-trigger").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedTrackId = btn.dataset.trackId;
          render();
          window.scrollTo({ top: 0, behavior: "smooth" });
        });
      });

      main.querySelectorAll(".seg-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedLineagePageId = btn.dataset.lineageId;
          render();
        });
      });
    }

    document.querySelectorAll(".nav-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.page = btn.dataset.page;
        render();
      });
    });

    initFilters();
    render();
  </script>
</body>
</html>
"""


def main() -> None:
    """Build music_rm/rm_midnight_gallery.html."""
    payload = build_payload()
    payload_json = json.dumps(payload, ensure_ascii=False)
    html = HTML_TEMPLATE.replace("__PAYLOAD_JSON__", payload_json)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    size_mb = OUTPUT_HTML.stat().st_size / (1024 * 1024)
    print(f"Generated {OUTPUT_HTML} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
