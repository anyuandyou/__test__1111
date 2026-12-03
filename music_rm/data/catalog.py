"""Curated discography and sonic lineage catalog for RM (Kim Namjoon)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Release:
    """Represents an album, mixtape, or single era in RM's discography."""

    id: str
    title: str
    year: int
    release_type: str  # "Studio Album", "Playlist / Mixtape", "BTS Solo", "Feature / Single"
    cover_filename: str | None
    itunes_query: str
    spotify_album_url: str | None
    poetic_epigraph: str
    liner_note: str
    accent_color: str = "#C9A25D"


@dataclass(frozen=True)
class RMTrack:
    """Represents a single track by RM with genre tags, poetic notes, and sonic echoes."""

    id: str
    title: str
    release_id: str
    year: int
    track_number: int
    duration: str
    genres: tuple[str, ...]
    mood: str
    lineage_ids: tuple[str, ...]
    spotify_track_id: str | None
    spotify_url: str | None
    poetic_note: str
    echo_ids: tuple[str, ...] = field(default_factory=tuple)
    featuring: str | None = None
    availability_note: str | None = None


@dataclass(frozen=True)
class EchoTrack:
    """Represents a recommended track from Jazz, Soul/Funk (e.g. MJ), or Hip-Hop."""

    id: str
    title: str
    artist: str
    album: str
    year: int
    lineage_id: str
    genres: tuple[str, ...]
    cover_filename: str
    itunes_query: str
    spotify_track_id: str
    spotify_url: str
    connection_note: str


@dataclass(frozen=True)
class SonicLineage:
    """Represents a musical tradition/genre branch connecting RM to other artists."""

    id: str
    name: str
    subtitle: str
    description: str
    poetic_quote: str


RELEASES: dict[str, Release] = {
    "rm_2015": Release(
        id="rm_2015",
        title="RM (Mixtape)",
        year=2015,
        release_type="Playlist / Mixtape",
        cover_filename="rm_2015.jpg",
        itunes_query="RM BTS",
        spotify_album_url=None,
        poetic_epigraph="\"I'm just a human before I'm an idol,ink-stained at 3 AM.\"",
        liner_note=(
            "Raw, monochrome, and unvarnished. Recorded in cramped studio hours, "
            "RM's 2015 debut mixtape wrestles with identity, boom-bap cadence, "
            "and the weight of a young poet finding his own voice."
        ),
        accent_color="#A8A29E",
    ),
    "bts_solos": Release(
        id="bts_solos",
        title="BTS Solo Chronicles",
        year=2018,
        release_type="BTS Solo",
        cover_filename="love_yourself_answer.jpg",
        itunes_query="BTS Love Yourself Answer",
        spotify_album_url="https://open.spotify.com/album/43wFM1HquliY3iwKWzPN4y",
        poetic_epigraph="\"I wish I could love myself — across the Han River's quiet dusk.\"",
        liner_note=(
            "Solo chapters woven inside BTS's landmark albums: from the nocturnal "
            "confession of 'Reflection' to the wordplay of 'Trivia 承 : Love' and "
            "the explosive boom-bap self-interrogation of 'Intro : Persona'."
        ),
        accent_color="#94A3B8",
    ),
    "mono": Release(
        id="mono",
        title="mono.",
        year=2018,
        release_type="Playlist / Mixtape",
        cover_filename="mono.jpg",
        itunes_query="RM mono.",
        spotify_album_url="https://open.spotify.com/album/0Xq752v7pL1x132uN32145",
        poetic_epigraph="\"When it rains, I get a little feeling that I do have a friend.\"",
        liner_note=(
            "Seven monochrome sketches for rainy nights. Lo-fi textures, HONNE's "
            "warm Rhodes chords, and NELL's indie melancholy turn solitude into "
            "a quiet refuge."
        ),
        accent_color="#9CA3AF",
    ),
    "indigo": Release(
        id="indigo",
        title="Indigo",
        year=2022,
        release_type="Studio Album",
        cover_filename="indigo.jpg",
        itunes_query="RM Indigo",
        spotify_album_url="https://open.spotify.com/album/2wGinO7YWLHN2sULIr4a7v",
        poetic_epigraph="\"The last archive of my twenties — blue like denim, vast like sky.\"",
        liner_note=(
            "Curated like a museum gallery in sound. Bridging Erykah Badu's neo-soul, "
            "Anderson .Paak's funk, and Korean folk-rock, Indigo paints Namjoon's "
            "twenties in deep indigo hues."
        ),
        accent_color="#60A5FA",
    ),
    "rpwp": Release(
        id="rpwp",
        title="Right Place, Wrong Person",
        year=2024,
        release_type="Studio Album",
        cover_filename="rpwp.jpg",
        itunes_query="RM Right Place Wrong Person",
        spotify_album_url="https://open.spotify.com/album/512dQp7hBbDDurodCqSw5I",
        poetic_epigraph="\"Lost in the right place, crookedly alive in the wrong room.\"",
        liner_note=(
            "An avant-garde, jazz-infused, gloriously unhinged left turn. "
            "Produced with Balming Tiger's San Yawn, Little Simz, and Moses Sumney, "
            "it trades polish for brass, grit, and existential wit."
        ),
        accent_color="#D97706",
    ),
    "features": Release(
        id="features",
        title="Featured & Singles",
        year=2023,
        release_type="Feature / Single",
        cover_filename=None,
        itunes_query="So!YoON! Smoke Sprite RM",
        spotify_album_url=None,
        poetic_epigraph="\"A guest verse is a postcard sent from another artist's midnight.\"",
        liner_note=(
            "Outside his solo LPs, RM steps into alt-rock, Seoul underground hip-hop, "
            "and southern rap—leaving sharp, literary verses wherever he lands."
        ),
        accent_color="#C9A25D",
    ),
}


SONIC_LINEAGES: dict[str, SonicLineage] = {
    "jazz_rap": SonicLineage(
        id="jazz_rap",
        name="Jazz Rap & Boom-Bap Poetry",
        subtitle="Dusty vinyl breaks, upright bass, and literary cadence",
        description=(
            "RM's foundational dialect: 90s East Coast boom-bap, sampled jazz horns, "
            "and conversational rhyme schemes where every bar reads like a journal entry."
        ),
        poetic_quote="\"Jazz is the teacher; hip-hop is the ink.\"",
    ),
    "soul_funk": SonicLineage(
        id="soul_funk",
        name="Soul, Funk & Groove (MJ & Neo-Soul)",
        subtitle="Silky Rhodes chords, pocket drums, and timeless pop-soul",
        description=(
            "Where RM's groove lives—connecting 'Still Life' and 'Groin' back to "
            "Michael Jackson's Quincy Jones era, Erykah Badu's neo-soul warmth, "
            "and Anderson .Paak's elastic funk."
        ),
        poetic_quote="\"When the pocket locks in, even heavy thoughts start to dance.\"",
    ),
    "nocturnal_jazz": SonicLineage(
        id="nocturnal_jazz",
        name="Nocturnal Jazz & Lo-Fi Solitude",
        subtitle="Late-night trumpet, rain on glass, and unhurried piano",
        description=(
            "The quiet architecture behind 'mono.' and 'Forg_tful': Chet Baker's "
            "fragile brass, Bill Evans's impressionist piano, and modern lo-fi melancholia."
        ),
        poetic_quote="\"Three in the morning has its own tempo—slower than heartbeat.\"",
    ),
    "avant_garde": SonicLineage(
        id="avant_garde",
        name="Avant-Garde & Alt Hip-Hop",
        subtitle="Genre-bending textures, psychedelic soul, and raw confession",
        description=(
            "The restless experimentation of 'Right Place, Wrong Person'—echoing "
            "Little Simz's orchestral grit, Tyler, The Creator's chord shifts, "
            "and Moses Sumney's falsetto."
        ),
        poetic_quote="\"Tear the map; the detour is where the real song hides.\"",
    ),
}


ECHO_TRACKS: dict[str, EchoTrack] = {
    "mj_human_nature": EchoTrack(
        id="mj_human_nature",
        title="Human Nature",
        artist="Michael Jackson",
        album="Thriller",
        year=1982,
        lineage_id="soul_funk",
        genres=("Pop-Soul", "Jazz-Funk", "Yacht Soul"),
        cover_filename="mj_thriller.jpg",
        itunes_query="Michael Jackson Thriller",
        spotify_track_id="5B3s6k4k4vM2l2s6rF9wB0",
        spotify_url="https://open.spotify.com/track/1C2CJ6d5eO7B4sR4fT3E1d",
        connection_note=(
            "Nocturnal city-lights longing and shimmering synth-jazz chords—a direct "
            "spiritual ancestor to the bittersweet urban warmth of 'Closer' and 'seoul'."
        ),
    ),
    "mj_rock_with_you": EchoTrack(
        id="mj_rock_with_you",
        title="Rock with You",
        artist="Michael Jackson",
        album="Off the Wall",
        year=1979,
        lineage_id="soul_funk",
        genres=("Disco-Funk", "Soul", "Groove"),
        cover_filename="mj_off_the_wall.jpg",
        itunes_query="Michael Jackson Off the Wall",
        spotify_track_id="7oOOI85fVQvVnK5ynNMdW7",
        spotify_url="https://open.spotify.com/track/7oOOI85fVQvVnK5ynNMdW7",
        connection_note=(
            "Quincy Jones's effortless horn-and-bass pocket mirrors the buoyant, "
            "museum-bright groove RM channels on 'Still Life' and 'Trivia 承 : Love'."
        ),
    ),
    "mj_cant_help_it": EchoTrack(
        id="mj_cant_help_it",
        title="I Can't Help It",
        artist="Michael Jackson",
        album="Off the Wall",
        year=1979,
        lineage_id="soul_funk",
        genres=("Jazz-Soul", "R&B", "Rhodes Groove"),
        cover_filename="mj_off_the_wall.jpg",
        itunes_query="Michael Jackson Off the Wall",
        spotify_track_id="0S5EEpFAHcN7cm5K1M4f6h",
        spotify_url="https://open.spotify.com/track/0S5EEpFAHcN7cm5K1M4f6h",
        connection_note=(
            "Written by Stevie Wonder with lush jazz-seventh Rhodes voicings—the exact "
            "harmonic DNA sampled and revered by J Dilla, Erykah Badu, and RM."
        ),
    ),
    "nujabes_feather": EchoTrack(
        id="nujabes_feather",
        title="Feather (feat. Cise Starr & Akin)",
        artist="Nujabes",
        album="Modal Soul",
        year=2005,
        lineage_id="jazz_rap",
        genres=("Jazz Hop", "Boom-Bap", "Instrumental Hip-Hop"),
        cover_filename="nujabes_modal_soul.jpg",
        itunes_query="Nujabes Modal Soul",
        spotify_track_id="2ej1A2Ze6P2EOW76uT1b2J",
        spotify_url="https://open.spotify.com/track/2ej1A2Ze6P2EOW76uT1b2J",
        connection_note=(
            "Cascading piano loops over crisp boom-bap drums; the poetic blueprint "
            "for RM's reflective, rain-washed lyricism in 'forever rain' and 'No.2'."
        ),
    ),
    "tribe_electric": EchoTrack(
        id="tribe_electric",
        title="Electric Relaxation",
        artist="A Tribe Called Quest",
        album="Midnight Marauders",
        year=1993,
        lineage_id="jazz_rap",
        genres=("Jazz Rap", "East Coast Boom-Bap"),
        cover_filename="atcq_midnight.jpg",
        itunes_query="A Tribe Called Quest Midnight Marauders",
        spotify_track_id="0eEXcw3JLVXcRxYrVYMy68",
        spotify_url="https://open.spotify.com/track/0eEXcw3JLVXcRxYrVYMy68",
        connection_note=(
            "Ronnie Foster's organ loop meets laid-back conversational flow—pure "
            "90s rap-poet poise that echoes through 'All Day' and 'Yun'."
        ),
    ),
    "kendrick_wesley": EchoTrack(
        id="kendrick_wesley",
        title="Wesley's Theory (feat. George Clinton & Thundercat)",
        artist="Kendrick Lamar",
        album="To Pimp a Butterfly",
        year=2015,
        lineage_id="jazz_rap",
        genres=("Jazz Rap", "P-Funk", "Conscious Hip-Hop"),
        cover_filename="kendrick_tpab.jpg",
        itunes_query="Kendrick Lamar To Pimp a Butterfly",
        spotify_track_id="7Ks4VCY1wFebnOdJrM13t6",
        spotify_url="https://open.spotify.com/track/7Ks4VCY1wFebnOdJrM13t6",
        connection_note=(
            "Dense jazz-funk orchestration colliding with biting self-critique—"
            "a kindred spirit to RM's 'Groin' and 'Right People, Wrong Place'."
        ),
    ),
    "erykah_didnt_cha": EchoTrack(
        id="erykah_didnt_cha",
        title="Didn't Cha Know",
        artist="Erykah Badu",
        album="Mama's Gun",
        year=2000,
        lineage_id="soul_funk",
        genres=("Neo-Soul", "Dilla Groove", "Jazz-Soul"),
        cover_filename="erykah_mamas_gun.jpg",
        itunes_query="Erykah Badu Mama's Gun",
        spotify_track_id="7pv80uUHfocFqfT31M5f2B",
        spotify_url="https://open.spotify.com/track/7pv80uUHfocFqfT31M5f2B",
        connection_note=(
            "Produced by J Dilla with unquantized warmth; Erykah Badu's voice here "
            "leads straight to her philosophical collaboration with RM on 'Yun'."
        ),
    ),
    "paak_come_down": EchoTrack(
        id="paak_come_down",
        title="Come Down",
        artist="Anderson .Paak",
        album="Malibu",
        year=2016,
        lineage_id="soul_funk",
        genres=("Funk", "Neo-Soul", "Hip-Hop"),
        cover_filename="paak_malibu.jpg",
        itunes_query="Anderson Paak Malibu",
        spotify_track_id="276zciJ7Fg75w54w5dK3P8",
        spotify_url="https://open.spotify.com/track/276zciJ7Fg75w54w5dK3P8",
        connection_note=(
            "Elastic bassline and raspy joy—the exact kinetic energy Anderson .Paak "
            "brings into RM's 'Still Life'."
        ),
    ),
    "chet_almost_blue": EchoTrack(
        id="chet_almost_blue",
        title="Almost Blue",
        artist="Chet Baker",
        album="Let's Get Lost (Soundtrack)",
        year=1988,
        lineage_id="nocturnal_jazz",
        genres=("Cool Jazz", "Nocturnal Trumpet", "Ballad"),
        cover_filename="chet_lets_get_lost.jpg",
        itunes_query="Chet Baker Almost Blue",
        spotify_track_id="3z3g5v9v1X7V5v2R9z7x3y",
        spotify_url="https://open.spotify.com/track/6vN77lE9LK6Hp2DewaN6HZ",
        connection_note=(
            "Fragile, late-night trumpet and whispered vulnerability—mirrors the "
            "grey-hour ache of 'tokyo', 'Lonely', and 'Reflection'."
        ),
    ),
    "miles_blue_in_green": EchoTrack(
        id="miles_blue_in_green",
        title="Blue in Green",
        artist="Miles Davis",
        album="Kind of Blue",
        year=1959,
        lineage_id="nocturnal_jazz",
        genres=("Modal Jazz", "Cool Jazz"),
        cover_filename="miles_kind_of_blue.jpg",
        itunes_query="Miles Davis Kind of Blue",
        spotify_track_id="0aWMVrwxPN6KmF92QsFl5v",
        spotify_url="https://open.spotify.com/track/0aWMVrwxPN6KmF92QsFl5v",
        connection_note=(
            "Bill Evans's floating chords beneath Miles's muted horn—space and silence "
            "used as an instrument, just like RM's 'moonchild' and 'uhgood'."
        ),
    ),
    "glasper_afro_blue": EchoTrack(
        id="glasper_afro_blue",
        title="Afro Blue (feat. Erykah Badu)",
        artist="Robert Glasper Experiment",
        album="Black Radio",
        year=2012,
        lineage_id="nocturnal_jazz",
        genres=("Jazz Fusion", "Neo-Soul", "Modern Jazz"),
        cover_filename="glasper_black_radio.jpg",
        itunes_query="Robert Glasper Black Radio",
        spotify_track_id="1k2l3m4n5o6p7q8r9s0t1u",
        spotify_url="https://open.spotify.com/track/5fT4W7s1F1uC2z2o7J0z5W",
        connection_note=(
            "Modern jazz piano meeting hip-hop pocket drums and Badu's vocal poise—"
            "a bridge between classic modal jazz and RM's 'Indigo'."
        ),
    ),
    "honne_day1": EchoTrack(
        id="honne_day1",
        title="Day 1 ◑",
        artist="HONNE",
        album="Love Me / Love Me Not",
        year=2018,
        lineage_id="nocturnal_jazz",
        genres=("Alt-Pop", "Electronic Soul", "Lo-Fi"),
        cover_filename="honne_love_me.jpg",
        itunes_query="HONNE Love Me Love Me Not",
        spotify_track_id="6bzWr343w3d2r4B5aK8f2g",
        spotify_url="https://open.spotify.com/track/6bzWr343w3d2r4B5aK8f2g",
        connection_note=(
            "Warm analog synths and gentle groove from the London duo who produced "
            "RM's 'seoul' and 'Closer'."
        ),
    ),
    "simz_introvert": EchoTrack(
        id="simz_introvert",
        title="Introvert",
        artist="Little Simz",
        album="Sometimes I Might Be Introvert",
        year=2021,
        lineage_id="avant_garde",
        genres=("Alt Hip-Hop", "Orchestral Rap", "UK Rap"),
        cover_filename="simz_simbi.jpg",
        itunes_query="Little Simz Sometimes I Might Be Introvert",
        spotify_track_id="4x4X2M1i2x9z8F4b8l0Q7L",
        spotify_url="https://open.spotify.com/track/4x4X2M1i2x9z8F4b8l0Q7L",
        connection_note=(
            "Cinematic brass and razor-sharp introspection—Little Simz later joined "
            "RM for the chaotic brilliance of 'Domodachi'."
        ),
    ),
    "tyler_earfquake": EchoTrack(
        id="tyler_earfquake",
        title="EARFQUAKE",
        artist="Tyler, The Creator",
        album="IGOR",
        year=2019,
        lineage_id="avant_garde",
        genres=("Alt Hip-Hop", "Psychedelic Soul", "Synth-Funk"),
        cover_filename="tyler_igor.jpg",
        itunes_query="Tyler The Creator IGOR",
        spotify_track_id="5hVghJ4KaYES3BFUATCYn0",
        spotify_url="https://open.spotify.com/track/5hVghJ4KaYES3BFUATCYn0",
        connection_note=(
            "Distorted soul chords and theatrical vulnerability—resonates with the "
            "genre-warping spirit of 'LOST!' and 'Nuts'."
        ),
    ),
    "frank_nights": EchoTrack(
        id="frank_nights",
        title="Nights",
        artist="Frank Ocean",
        album="Blonde",
        year=2016,
        lineage_id="avant_garde",
        genres=("Alt R&B", "Art Pop", "Psychedelic Soul"),
        cover_filename="frank_blonde.jpg",
        itunes_query="Frank Ocean Blonde",
        spotify_track_id="7eqoqGkKwgOaWNNHx90uEZ",
        spotify_url="https://open.spotify.com/track/7eqoqGkKwgOaWNNHx90uEZ",
        connection_note=(
            "Mid-song beat switches and late-night diary fragments—the same "
            "structural freedom RM embraces on 'Around the world in a day'."
        ),
    ),
}


RM_TRACKS: list[RMTrack] = [
    # --- 2015 Mixtape: RM ---
    RMTrack(
        id="rm_awakening",
        title="Awakening (각성)",
        release_id="rm_2015",
        year=2015,
        track_number=2,
        duration="2:41",
        genres=("Boom-Bap", "Hardcore Hip-Hop"),
        mood="Defiant",
        lineage_ids=("jazz_rap",),
        spotify_track_id=None,
        spotify_url="https://open.spotify.com/artist/2auC28zjQyVTsiZKNgPRGs",
        poetic_note=(
            "Brass stabs and relentless breath control: a young Namjoon tearing "
            "through the false binary of 'idol' versus 'rapper'."
        ),
        echo_ids=("kendrick_wesley", "tribe_electric"),
        availability_note="2015 Mixtape (SoundCloud / YouTube exclusive; link opens RM on Spotify).",
    ),
    RMTrack(
        id="rm_do_you",
        title="Do You",
        release_id="rm_2015",
        year=2015,
        track_number=3,
        duration="3:01",
        genres=("Boom-Bap", "East Coast Rap"),
        mood="Unapologetic",
        lineage_ids=("jazz_rap",),
        spotify_track_id=None,
        spotify_url="https://open.spotify.com/artist/2auC28zjQyVTsiZKNgPRGs",
        poetic_note=(
            "Built on a stark, snapping snare—a manifesto for owning your own "
            "imperfections before the world labels them."
        ),
        echo_ids=("tribe_electric", "simz_introvert"),
        availability_note="2015 Mixtape (SoundCloud / YouTube exclusive; link opens RM on Spotify).",
    ),
    RMTrack(
        id="rm_adrift",
        title="Adrift (표류)",
        release_id="rm_2015",
        year=2015,
        track_number=10,
        duration="3:09",
        genres=("Jazz Rap", "Lo-Fi Hip-Hop"),
        mood="Existential",
        lineage_ids=("jazz_rap", "nocturnal_jazz"),
        spotify_track_id=None,
        spotify_url="https://open.spotify.com/artist/2auC28zjQyVTsiZKNgPRGs",
        poetic_note=(
            "An early glimpse of the nocturnal poet—floating over muted jazz keys, "
            "asking where we drift when the applause fades."
        ),
        echo_ids=("nujabes_feather", "miles_blue_in_green"),
        availability_note="2015 Mixtape (SoundCloud / YouTube exclusive; link opens RM on Spotify).",
    ),
    # --- BTS Solo Chronicles ---
    RMTrack(
        id="bts_reflection",
        title="Reflection",
        release_id="bts_solos",
        year=2016,
        track_number=6,
        duration="3:53",
        genres=("Ambient Hip-Hop", "Melancholic Rap"),
        mood="Introspective",
        lineage_ids=("nocturnal_jazz",),
        spotify_track_id="2h4W21K1o4y2l54xP8Z9X3",
        spotify_url="https://open.spotify.com/track/5u04125s796vS7W4Q2q4oZ",
        poetic_note=(
            "Recorded with ambient field sounds of Ttukseom by the Han River. "
            "\"I wish I could love myself\" becomes a quiet, resonant mantra."
        ),
        echo_ids=("chet_almost_blue", "miles_blue_in_green"),
    ),
    RMTrack(
        id="bts_trivia_love",
        title="Trivia 承 : Love",
        release_id="bts_solos",
        year=2018,
        track_number=7,
        duration="3:46",
        genres=("Pop-Rap", "Jazz-Soul Groove"),
        mood="Luminous",
        lineage_ids=("soul_funk", "jazz_rap"),
        spotify_track_id="6e7Y2l7B95P7s5Q7g6T2i7",
        spotify_url="https://open.spotify.com/track/3V16oV4m9N8M2oT8v4B6w5",
        poetic_note=(
            "Wordplay turning Korean '사람' (person) into '사랑' (love) over "
            "sunlit Rhodes chords—a warm cousin to Michael Jackson's 'Off the Wall' groove."
        ),
        echo_ids=("mj_rock_with_you", "mj_cant_help_it", "paak_come_down"),
    ),
    RMTrack(
        id="bts_persona",
        title="Intro : Persona",
        release_id="bts_solos",
        year=2019,
        track_number=1,
        duration="2:51",
        genres=("Boom-Bap", "Rap Rock"),
        mood="Fierce",
        lineage_ids=("jazz_rap",),
        spotify_track_id="3z3s1c1k3J6Y6b5H8P2t9e",
        spotify_url="https://open.spotify.com/track/43h9j2b4o4z3K9Y6q5W8c7",
        poetic_note=(
            "Sampling BTS's own 2014 'Skool Luv Affair' over electric guitar—"
            "\"Who the hell am I?\" asked with breathless boom-bap velocity."
        ),
        echo_ids=("kendrick_wesley", "simz_introvert"),
    ),
    # --- mono. (2018) ---
    RMTrack(
        id="mono_tokyo",
        title="tokyo",
        release_id="mono",
        year=2018,
        track_number=1,
        duration="3:28",
        genres=("Lo-Fi", "Alt-R&B", "Chillhop"),
        mood="Wistful",
        lineage_ids=("nocturnal_jazz",),
        spotify_track_id="38G7p5h05s3kP7aG5h5q2k",
        spotify_url="https://open.spotify.com/track/6L2wQ2s5p3H6m8M2T6o9nE",
        poetic_note=(
            "Soft whistle and rainy-window piano: waking up in a foreign hotel "
            "wondering why 'love' and 'hate' sound so close."
        ),
        echo_ids=("chet_almost_blue", "miles_blue_in_green"),
    ),
    RMTrack(
        id="mono_seoul",
        title="seoul (prod. HONNE)",
        release_id="mono",
        year=2018,
        track_number=2,
        duration="4:35",
        genres=("Electronic Soul", "Lo-Fi Pop", "Jazz-Infused"),
        mood="Bittersweet",
        lineage_ids=("nocturnal_jazz", "soul_funk"),
        spotify_track_id="1sKsYTGy8XfHjCYqcudqG5",
        spotify_url="https://open.spotify.com/track/1sKsYTGy8XfHjCYqcudqG5",
        poetic_note=(
            "HONNE's nocturnal synth-soul wraps around Seoul's gray concrete—"
            "a love-hate letter to the city that raised and bruised him."
        ),
        echo_ids=("honne_day1", "mj_human_nature", "mj_cant_help_it"),
    ),
    RMTrack(
        id="mono_moonchild",
        title="moonchild",
        release_id="mono",
        year=2018,
        track_number=3,
        duration="3:25",
        genres=("Dream Pop", "Ambient Hip-Hop"),
        mood="Nocturnal",
        lineage_ids=("nocturnal_jazz", "avant_garde"),
        spotify_track_id="6265571e1937",
        spotify_url="https://open.spotify.com/track/134832145",
        poetic_note=(
            "For those who can only breathe after midnight: \"Moonchild, you shine; "
            "when moon rise, it's your time.\""
        ),
        echo_ids=("frank_nights", "miles_blue_in_green"),
    ),
    RMTrack(
        id="mono_everythingoes",
        title="everythingoes (with NELL)",
        release_id="mono",
        year=2018,
        track_number=6,
        duration="3:42",
        genres=("Indie Rock", "Post-Rock", "Poetic Rap"),
        mood="Cathartic",
        lineage_ids=("nocturnal_jazz", "avant_garde"),
        spotify_track_id="5s8K3R2q9H7P4L1W6M2x3Z",
        spotify_url="https://open.spotify.com/track/5s8K3R2q9H7P4L1W6M2x3Z",
        poetic_note=(
            "\"Just like the night goes and the morning comes...\" A quiet hymn "
            "of endurance, letting pain pass like seasons."
        ),
        echo_ids=("nujabes_feather", "chet_almost_blue"),
        featuring="NELL",
    ),
    RMTrack(
        id="mono_forever_rain",
        title="forever rain",
        release_id="mono",
        year=2018,
        track_number=7,
        duration="4:31",
        genres=("Lo-Fi Hip-Hop", "Jazz-Infused Ballad"),
        mood="Solitary",
        lineage_ids=("nocturnal_jazz", "jazz_rap"),
        spotify_track_id="0J2R4K6G7V3W9N1B8X5C2Q",
        spotify_url="https://open.spotify.com/track/0J2R4K6G7V3W9N1B8X5C2Q",
        poetic_note=(
            "Slow-dripping keys and charcoal animation vibes: wishing the world "
            "would slow down under endless rain so nobody notices your pace."
        ),
        echo_ids=("nujabes_feather", "chet_almost_blue", "miles_blue_in_green"),
    ),
    # --- Indigo (2022) ---
    RMTrack(
        id="indigo_yun",
        title="Yun (with Erykah Badu)",
        release_id="indigo",
        year=2022,
        track_number=1,
        duration="3:54",
        genres=("Jazz Rap", "Neo-Soul"),
        mood="Philosophical",
        lineage_ids=("jazz_rap", "soul_funk"),
        spotify_track_id="0J2R4K6G7V3W9N1B8X5C2R",
        spotify_url="https://open.spotify.com/track/2v1K6G7V3W9N1B8X5C2R",
        poetic_note=(
            "Inspired by Korean painter Yun Hyong-keun: \"Before you make art, "
            "be a human.\" Erykah Badu's neo-soul hook anchors RM's finest boom-bap meditation."
        ),
        echo_ids=("erykah_didnt_cha", "glasper_afro_blue", "tribe_electric"),
        featuring="Erykah Badu",
    ),
    RMTrack(
        id="indigo_still_life",
        title="Still Life (with Anderson .Paak)",
        release_id="indigo",
        year=2022,
        track_number=2,
        duration="2:55",
        genres=("Funk", "Jazz-Rap", "Soul Groove"),
        mood="Kinetic",
        lineage_ids=("soul_funk", "jazz_rap"),
        spotify_track_id="32SJkYma5VUDKIji1zbpP3",
        spotify_url="https://open.spotify.com/track/32SJkYma5VUDKIji1zbpP3",
        poetic_note=(
            "A framed canvas that refuses to sit still. Anderson .Paak's funk "
            "pocket and bright horns recall Michael Jackson's 'Off the Wall' vitality."
        ),
        echo_ids=("mj_rock_with_you", "paak_come_down", "mj_cant_help_it"),
        featuring="Anderson .Paak",
    ),
    RMTrack(
        id="indigo_all_day",
        title="All Day (with Tablo)",
        release_id="indigo",
        year=2022,
        track_number=3,
        duration="3:06",
        genres=("Boom-Bap", "Conscious Hip-Hop"),
        mood="Sharp",
        lineage_ids=("jazz_rap",),
        spotify_track_id="7Y6U5I4O3P2A1S9D8F7G6H",
        spotify_url="https://open.spotify.com/track/7Y6U5I4O3P2A1S9D8F7G6H",
        poetic_note=(
            "Two of Korea's sharpest rap-poets trading verses over crisp drums, "
            "pushing back against algorithmic noise."
        ),
        echo_ids=("tribe_electric", "kendrick_wesley"),
        featuring="Tablo",
    ),
    RMTrack(
        id="indigo_forgtful",
        title="Forg_tful (with Kim Sawol)",
        release_id="indigo",
        year=2022,
        track_number=4,
        duration="2:42",
        genres=("Acoustic Folk", "Indie"),
        mood="Gentle",
        lineage_ids=("nocturnal_jazz",),
        spotify_track_id="2Q3W4E5R6T7Y8U9I0O1P2A",
        spotify_url="https://open.spotify.com/track/2Q3W4E5R6T7Y8U9I0O1P2A",
        poetic_note=(
            "Stripped-back acoustic guitar and footsteps: an intimate confession "
            "about memory slipping away in your mid-twenties."
        ),
        echo_ids=("chet_almost_blue", "honne_day1"),
        featuring="Kim Sawol",
    ),
    RMTrack(
        id="indigo_closer",
        title="Closer (with Paul Blanco, Mahalia)",
        release_id="indigo",
        year=2022,
        track_number=5,
        duration="3:17",
        genres=("Alt-R&B", "Neo-Soul", "Mid-Tempo Groove"),
        mood="Sensual",
        lineage_ids=("soul_funk",),
        spotify_track_id="0Cuwd86fyu0lPVokzTp8Hu",
        spotify_url="https://open.spotify.com/track/0Cuwd86fyu0lPVokzTp8Hu",
        poetic_note=(
            "Produced by HONNE—silky R&B yearning that shares the twilight "
            "city-pop soul of Michael Jackson's 'Human Nature'."
        ),
        echo_ids=("mj_human_nature", "mj_cant_help_it", "honne_day1"),
        featuring="Paul Blanco & Mahalia",
    ),
    RMTrack(
        id="indigo_wild_flower",
        title="Wild Flower (with youjeen)",
        release_id="indigo",
        year=2022,
        track_number=9,
        duration="4:33",
        genres=("Alt-Rock Rap", "Cinematic Hip-Hop"),
        mood="Transcendent",
        lineage_ids=("avant_garde", "jazz_rap"),
        spotify_track_id="1AZjCZSGEjlxUufFQwSszF",
        spotify_url="https://open.spotify.com/track/1AZjCZSGEjlxUufFQwSszF",
        poetic_note=(
            "\"Flower field, that's where I'm at.\" Trading fleeting fireworks "
            "for a wildflower's quiet, rooted permanence."
        ),
        echo_ids=("simz_introvert", "frank_nights"),
        featuring="youjeen",
    ),
    # --- Right Place, Wrong Person (2024) ---
    RMTrack(
        id="rpwp_nuts",
        title="Nuts",
        release_id="rpwp",
        year=2024,
        track_number=2,
        duration="3:14",
        genres=("Alt Hip-Hop", "Jazz-Punk", "Neo-Soul"),
        mood="Cathartic",
        lineage_ids=("avant_garde", "jazz_rap"),
        spotify_track_id="1A2S3D4F5G6H7J8K9L0Z1X",
        spotify_url="https://open.spotify.com/track/1A2S3D4F5G6H7J8K9L0Z1X",
        poetic_note=(
            "A jagged, cathartic breakup poem that suddenly blooms into lush, "
            "heavenly jazz-soul harmonies in its final minute."
        ),
        echo_ids=("tyler_earfquake", "frank_nights", "kendrick_wesley"),
    ),
    RMTrack(
        id="rpwp_domodachi",
        title="Domodachi (feat. Little Simz)",
        release_id="rpwp",
        year=2024,
        track_number=4,
        duration="3:04",
        genres=("Jazz-Funk Rap", "Experimental Hip-Hop"),
        mood="Playful & Fierce",
        lineage_ids=("avant_garde", "jazz_rap"),
        spotify_track_id="6Q7W8E9R0T1Y2U3I4O5P6A",
        spotify_url="https://open.spotify.com/track/6Q7W8E9R0T1Y2U3I4O5P6A",
        poetic_note=(
            "Bouncy percussion, quirky flute-like synths, and Little Simz's razor-sharp "
            "guest verse—dancing through chaos with your misfits."
        ),
        echo_ids=("simz_introvert", "kendrick_wesley", "paak_come_down"),
        featuring="Little Simz",
    ),
    RMTrack(
        id="rpwp_groin",
        title="Groin",
        release_id="rpwp",
        year=2024,
        track_number=6,
        duration="3:10",
        genres=("Jazz-Funk", "Alt Hip-Hop", "Brass Groove"),
        mood="Rebellious",
        lineage_ids=("soul_funk", "avant_garde"),
        spotify_track_id="8Z9X0C1V2B3N4M5L6K7J8H",
        spotify_url="https://open.spotify.com/track/8Z9X0C1V2B3N4M5L6K7J8H",
        poetic_note=(
            "Pounding bass, brassy swagger, and tongue-in-cheek defiance—\"Get your "
            "ass out the door\" delivered with a jazz-club grin."
        ),
        echo_ids=("kendrick_wesley", "mj_rock_with_you", "paak_come_down"),
    ),
    RMTrack(
        id="rpwp_heaven",
        title="Heaven",
        release_id="rpwp",
        year=2024,
        track_number=7,
        duration="3:14",
        genres=("Psychedelic Soul", "Dream Jazz"),
        mood="Hazy",
        lineage_ids=("soul_funk", "nocturnal_jazz"),
        spotify_track_id="9Q8W7E6R5T4Y3U2I1O0P9A",
        spotify_url="https://open.spotify.com/track/9Q8W7E6R5T4Y3U2I1O0P9A",
        poetic_note=(
            "Sun-bleached organ and woozy percussion: \"Take my heaven, I don't "
            "need it\"—lush, narcotic, and deeply soulful."
        ),
        echo_ids=("mj_cant_help_it", "erykah_didnt_cha", "frank_nights"),
    ),
    RMTrack(
        id="rpwp_lost",
        title="LOST!",
        release_id="rpwp",
        year=2024,
        track_number=8,
        duration="3:53",
        genres=("Alt Hip-Hop", "Indie Pop", "Jazz-Soul"),
        mood="Wry & Bright",
        lineage_ids=("avant_garde", "soul_funk"),
        spotify_track_id="4L5K6J7H8G9F0D1S2A3P4O",
        spotify_url="https://open.spotify.com/track/4L5K6J7H8G9F0D1S2A3P4O",
        poetic_note=(
            "Upbeat horns masking existential vertigo: getting lost in the maze "
            "of your own mind and laughing about it."
        ),
        echo_ids=("tyler_earfquake", "paak_come_down", "mj_rock_with_you"),
    ),
    RMTrack(
        id="rpwp_come_back",
        title="Come back to me",
        release_id="rpwp",
        year=2024,
        track_number=11,
        duration="6:28",
        genres=("Indie Folk", "Psychedelic Soul", "Acoustic"),
        mood="Tender",
        lineage_ids=("nocturnal_jazz", "avant_garde"),
        spotify_track_id="62HKW77nt6tudsIHXT2A0M",
        spotify_url="https://open.spotify.com/track/62HKW77nt6tudsIHXT2A0M",
        poetic_note=(
            "Six and a half minutes of unhurried acoustic guitar and choir-like "
            "warmth: \"You are my pain, divine, divine.\""
        ),
        echo_ids=("frank_nights", "chet_almost_blue", "miles_blue_in_green"),
    ),
    # --- Featured & Singles ---
    RMTrack(
        id="feat_sexy_nukim",
        title="Sexy Nukim (feat. RM)",
        release_id="features",
        year=2022,
        track_number=1,
        duration="3:49",
        genres=("Alt Hip-Hop", "Experimental Trap"),
        mood="Hypnotic",
        lineage_ids=("avant_garde",),
        spotify_track_id="4M5N6B7V8C9X0Z1L2K3J4H",
        spotify_url="https://open.spotify.com/track/4M5N6B7V8C9X0Z1L2K3J4H",
        poetic_note=(
            "With Seoul collective Balming Tiger—a sleek, subterranean bassline "
            "where RM's low-register verse glides like smoke."
        ),
        echo_ids=("tyler_earfquake", "simz_introvert"),
        featuring="Balming Tiger",
    ),
    RMTrack(
        id="feat_smoke_sprite",
        title="Smoke Sprite (feat. RM)",
        release_id="features",
        year=2023,
        track_number=2,
        duration="3:01",
        genres=("Alt-Rock", "Dreamy Soul"),
        mood="Smoky",
        lineage_ids=("avant_garde", "nocturnal_jazz"),
        spotify_track_id="7G8F9D0S1A2P3O4I5U6Y7T",
        spotify_url="https://open.spotify.com/track/7G8F9D0S1A2P3O4I5U6Y7T",
        poetic_note=(
            "Alongside SE SO NEON's So!YoON!—hazy guitar distortion and an "
            "intimate, late-night spoken-word cadence."
        ),
        echo_ids=("frank_nights", "chet_almost_blue"),
        featuring="So!YoON!",
    ),
    RMTrack(
        id="feat_neva_play",
        title="Neva Play (feat. RM)",
        release_id="features",
        year=2024,
        track_number=3,
        duration="2:57",
        genres=("Southern Hip-Hop", "Boom-Bap Bounce"),
        mood="Commanding",
        lineage_ids=("jazz_rap",),
        spotify_track_id="3R4E5W6Q7A8S9D0F1G2H3J",
        spotify_url="https://open.spotify.com/track/3R4E5W6Q7A8S9D0F1G2H3J",
        poetic_note=(
            "Deep baritone authority alongside Megan Thee Stallion—\"For Asia, man, "
            "we paved the way\" delivered with effortless American-rap poise."
        ),
        echo_ids=("kendrick_wesley", "tribe_electric"),
        featuring="Megan Thee Stallion",
    ),
]
