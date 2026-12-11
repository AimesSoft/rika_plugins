"""Cross-source anime ID lookup from two public community lists: Fribb/anime-lists (JSON) and
Anime-Lists/anime-lists (AniDB<->TVDB XML with season and episode offsets).

Both sources are returned as raw records and never merged into one conclusion. Big files are cached
for a while in a caller-chosen (or temporary) folder."""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HOSTS = {"raw.githubusercontent.com"}
FRIBB_URL = "https://raw.githubusercontent.com/Fribb/anime-lists/master/anime-list-full.json"
ALIST_URL = "https://raw.githubusercontent.com/Anime-Lists/anime-lists/master/anime-list.xml"
USER_AGENT = "NipaPlay-Rika-Skill/1.0 (anime-id-map; +https://github.com/AimesSoft/rika_plugins)"
MAX_BYTES = 64 * 1024 * 1024
DEFAULT_MAX_AGE_HOURS = 24.0
SOURCES = {
    "fribb": {"url": FRIBB_URL, "file": "fribb-anime-list-full.json", "label": "Fribb/anime-lists"},
    "anime_lists": {"url": ALIST_URL, "file": "anime-lists-anime-list.xml", "label": "Anime-Lists/anime-lists"},
}
NOTICE = ("Community-maintained external facts, not conclusions. The two sources are shown separately and "
          "never merged; whether and how a season or episode offset applies to a local file is for the caller to decide.")
# Query flag -> (Fribb key, Anime-Lists attributes that can match directly)
ID_FLAGS = {
    "anidb": ("anidb_id", ("anidbid",)),
    "anilist": ("anilist_id", ()),
    "mal": ("mal_id", ()),
    "kitsu": ("kitsu_id", ()),
    "tmdb": ("themoviedb_id", ("tmdbid", "tmdbtv")),
    "tvdb": ("tvdb_id", ("tvdbid",)),
    "imdb": ("imdb_id", ("imdbid",)),
}


# ---------------------------------------------------------------- transport

class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urllib.parse.urlsplit(newurl)
        if p.scheme != "https" or p.hostname not in HOSTS:
            raise RuntimeError("raw.githubusercontent.com redirected to another site")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class NotModified(Exception):
    pass


def download(url, dest, timeout=60, etag=None, meta_out=None):
    """Stream a public raw.githubusercontent.com file into dest (a new temp path).
    With an etag, asks the server first; raises NotModified (HTTP 304) when the cached copy is current."""
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or p.hostname not in HOSTS:
        raise ValueError("Expected a raw.githubusercontent.com URL")
    headers = {"User-Agent": USER_AGENT}
    if etag:
        headers["If-None-Match"] = etag
    request = urllib.request.Request(url, headers=headers)
    total = 0
    try:
        with urllib.request.build_opener(_Redirects()).open(request, timeout=timeout) as response, \
                open(dest, "wb") as stream:
            if meta_out is not None:
                meta_out["etag"] = response.headers.get("ETag")
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_BYTES:
                    raise ValueError("Download exceeds 64 MiB")
                stream.write(chunk)
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            raise NotModified() from None
        raise RuntimeError(f"raw.githubusercontent.com returned HTTP {exc.code}") from None
    except OSError as exc:
        reason = getattr(exc, "reason", exc)
        raise RuntimeError(f"raw.githubusercontent.com request failed: {type(reason).__name__}: {reason}") from None
    return total


# ---------------------------------------------------------------- validation

def validate_fribb(path):
    with open(path, "rb") as stream:
        data = json.loads(stream.read().decode("utf-8-sig"))
    if not isinstance(data, list) or not data or not all(isinstance(r, dict) for r in data[:50]):
        raise ValueError("Fribb list is not a JSON array of objects (changed or blocked?)")
    return len(data)


def validate_xml(path):
    count = 0
    with open(path, "rb") as stream:
        head = stream.read(4096).decode("utf-8", "replace")
    if re.search(r"<!DOCTYPE|<!ENTITY", head, re.I):
        raise ValueError("XML document declarations are not supported")
    for event, el in ET.iterparse(path, events=("end",)):
        if el.tag == "anime":
            count += 1
            el.clear()
    if count == 0:
        raise ValueError("Anime-Lists XML has no <anime> entries (changed or blocked?)")
    return count


VALIDATORS = {"fribb": validate_fribb, "anime_lists": validate_xml}


# ---------------------------------------------------------------- cache

def cache_dir(arg):
    if arg:
        folder = Path(arg).expanduser()
        if not folder.is_dir():
            raise ValueError(f"--cache-dir {folder} does not exist; create it first")
        return folder
    folder = Path(tempfile.gettempdir()) / "nipaplay-rika-anime-id-map"
    folder.mkdir(exist_ok=True)
    return folder


def _meta_path(folder, key):
    return folder / (SOURCES[key]["file"] + ".meta.json")


def read_meta(folder, key):
    try:
        meta = json.loads(_meta_path(folder, key).read_text("utf-8"))
        if (folder / SOURCES[key]["file"]).is_file() and isinstance(meta.get("fetched_at"), (int, float)):
            return meta
    except (OSError, ValueError):
        pass
    return None


def ensure(folder, key, max_age_hours, refresh):
    """Return (path, info). Downloads when missing, older than max_age_hours, or refresh.
    A stale copy with an ETag is revalidated first (HTTP 304 keeps it without downloading again);
    when the network fails, a stale copy is used and says so."""
    spec = SOURCES[key]
    path = folder / spec["file"]
    meta = read_meta(folder, key)
    now = time.time()
    if meta and not refresh and now - meta["fetched_at"] < max_age_hours * 3600:
        return path, {"cache": "hit", "fetched_at": _iso(meta["fetched_at"]), "records": meta.get("records"),
                      "bytes": meta.get("bytes")}
    fd, tmp = tempfile.mkstemp(prefix=spec["file"] + ".", suffix=".part", dir=folder)
    os.close(fd)
    got = {}
    try:
        size = download(spec["url"], tmp, etag=(meta or {}).get("etag") if not refresh else None, meta_out=got)
        records = VALIDATORS[key](tmp)
        os.replace(tmp, path)
    except NotModified:
        os.unlink(tmp)
        meta["fetched_at"] = now
        _meta_path(folder, key).write_text(json.dumps(meta), "utf-8")
        return path, {"cache": "revalidated", "fetched_at": _iso(now), "records": meta.get("records"),
                      "bytes": meta.get("bytes")}
    except BaseException as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        if meta and isinstance(exc, (RuntimeError, OSError)):
            return path, {"cache": "stale", "fetched_at": _iso(meta["fetched_at"]), "records": meta.get("records"),
                          "bytes": meta.get("bytes"),
                          "warning": f"Could not refresh ({exc}); using the older cached copy"}
        raise
    new = {"fetched_at": now, "records": records, "bytes": size, "url": spec["url"], "etag": got.get("etag")}
    _meta_path(folder, key).write_text(json.dumps(new), "utf-8")
    return path, {"cache": "refreshed" if meta else "downloaded", "fetched_at": _iso(now),
                  "records": records, "bytes": size}


def _iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat(timespec="seconds")


# ---------------------------------------------------------------- matching

def _values(value):
    """Flatten a Fribb value (int, str, list, or dict like {"tv": 1}) into strings."""
    if isinstance(value, dict):
        return [s for v in value.values() for s in _values(v)]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in _values(v)]
    return [] if value is None else [str(value)]


def fribb_matches(path, key, wanted, tmdb_type=None):
    with open(path, "rb") as stream:
        data = json.loads(stream.read().decode("utf-8-sig"))
    if key == "themoviedb_id" and tmdb_type:
        # Fribb's themoviedb_id is {"tv": id} or {"movie": id}; a TV id and a movie id can be the same number
        return [r for r in data if isinstance(r, dict) and isinstance(r.get(key), dict)
                and wanted in _values(r[key].get(tmdb_type))]
    return [r for r in data if isinstance(r, dict) and wanted in _values(r.get(key))]


def element_raw(el):
    """The element exactly as the file has it: attributes, text and children, nothing computed."""
    raw = {"tag": el.tag, "attributes": dict(el.attrib)}
    text = (el.text or "").strip()
    if text:
        raw["text"] = text
    children = [element_raw(child) for child in el]
    if children:
        raw["children"] = children
    return raw


def split_attr(value):
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def alist_matches(path, anidb_ids, attr_values):
    """Anime entries whose anidbid is in anidb_ids, or any listed attribute holds a wanted value."""
    found = []
    for event, el in ET.iterparse(path, events=("end",)):
        if el.tag != "anime":
            continue
        hit = el.get("anidbid") in anidb_ids
        if not hit:
            for attr, wanted in attr_values.items():
                if wanted in split_attr(el.get(attr)):
                    hit = True
                    break
        if hit:
            found.append(element_raw(el))
        el.clear()
    return found


# ---------------------------------------------------------------- commands

def cmd_lookup(args):
    given = [(flag, getattr(args, flag)) for flag in ID_FLAGS if getattr(args, flag) is not None]
    if len(given) != 1:
        raise ValueError("Give exactly one of --anidb --anilist --mal --kitsu --tmdb --tvdb --imdb")
    if args.tmdb_type and given[0][0] != "tmdb":
        raise ValueError("--tmdb-type only goes with --tmdb")
    flag, wanted = given[0]
    wanted = str(wanted).strip()
    if not re.fullmatch(r"[0-9A-Za-z_-]{1,32}", wanted):
        raise ValueError("The id looks invalid")
    fribb_key, alist_attrs = ID_FLAGS[flag]
    folder = cache_dir(args.cache_dir)
    fpath, finfo = ensure(folder, "fribb", args.max_age_hours, args.refresh)
    try:
        matches = fribb_matches(fpath, fribb_key, wanted, args.tmdb_type)
    except ValueError:  # a damaged cached copy: download once more instead of failing
        fpath, finfo = ensure(folder, "fribb", args.max_age_hours, True)
        finfo["note"] = "The cached copy could not be read and was downloaded again"
        matches = fribb_matches(fpath, fribb_key, wanted, args.tmdb_type)
    anidb_ids = {str(r["anidb_id"]) for r in matches if r.get("anidb_id") is not None}
    attr_values = {a: wanted for a in alist_attrs}
    if flag == "anidb":
        anidb_ids.add(wanted)
    apath, ainfo = ensure(folder, "anime_lists", args.max_age_hours, args.refresh)
    if flag == "tmdb" and args.tmdb_type:
        attr_values = {"tmdbtv" if args.tmdb_type == "tv" else "tmdbid": wanted}
    try:
        entries = alist_matches(apath, anidb_ids, attr_values)
    except ET.ParseError:
        apath, ainfo = ensure(folder, "anime_lists", args.max_age_hours, True)
        ainfo["note"] = "The cached copy could not be read and was downloaded again"
        entries = alist_matches(apath, anidb_ids, attr_values)
    notes = []
    if not matches:
        notes.append(f"Fribb/anime-lists has no record with {fribb_key} = {wanted}.")
    if not entries:
        notes.append("Anime-Lists/anime-lists has no entry for these ids (it only covers AniDB entries "
                     "that map to TVDB/TMDB).")
    if flag in ("anilist", "mal", "kitsu") and matches and not anidb_ids:
        notes.append("The Fribb record has no anidb_id, so the AniDB<->TVDB list could not be consulted.")
    total_f, total_a = len(matches), len(entries)
    if args.limit:
        matches, entries = matches[:args.limit], entries[:args.limit]
    return {
        "notice": NOTICE,
        "query": {"id_type": flag, "id": wanted, "cache_dir": str(folder)},
        "fribb": {"source": SOURCES["fribb"]["label"], "source_url": FRIBB_URL, **finfo,
                  "matched_by": fribb_key, "total_records": total_f,
                  "truncated": len(matches) < total_f, "records": matches},
        "anime_lists": {"source": SOURCES["anime_lists"]["label"], "source_url": ALIST_URL, **ainfo,
                        "matched_by": sorted(set(["anidbid (from Fribb)"] + list(alist_attrs)))
                        if flag != "anidb" else ["anidbid"],
                        "total_entries": total_a, "truncated": len(entries) < total_a, "entries": entries,
                        "format_note": ("Raw <anime> entries. Attributes such as defaulttvdbseason, episodeoffset, "
                                        "tmdbseason, tmdboffset and <mapping> (anidbseason, tvdbseason, start, end, "
                                        "offset, or ';a-b;' text) are the list's own wording; they are not applied here.")},
        "notes": notes,
    }


def cmd_cache_info(args):
    folder = cache_dir(args.cache_dir)
    now = time.time()
    rows = []
    for key, spec in SOURCES.items():
        meta = read_meta(folder, key)
        row = {"source": spec["label"], "source_url": spec["url"], "file": str(folder / spec["file"]),
               "cached": bool(meta)}
        if meta:
            age = (now - meta["fetched_at"]) / 3600
            row.update({"fetched_at": _iso(meta["fetched_at"]), "age_hours": round(age, 2),
                        "fresh_for_max_age": age < args.max_age_hours,
                        "records": meta.get("records"), "bytes": meta.get("bytes")})
        rows.append(row)
    return {"cache_dir": str(folder), "max_age_hours": args.max_age_hours, "sources": rows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--cache-dir", help="Existing folder for the cached files (default: a folder in the system "
                                           "temp directory)")
        p.add_argument("--max-age-hours", type=float, default=DEFAULT_MAX_AGE_HOURS,
                       help="Check a cached file older than this against the server (default 24; 0 always checks; an unchanged file is not downloaded again)")

    a = sub.add_parser("lookup", help="Find an anime by one id and show both sources' raw records")
    for flag in ID_FLAGS:
        a.add_argument("--" + flag, help=f"{flag} id")
    a.add_argument("--tmdb-type", choices=("tv", "movie"),
                   help="With --tmdb: only TV or only movie ids (the same number can be both)")
    a.add_argument("--refresh", action="store_true", help="Download both files again regardless of age")
    a.add_argument("--limit", type=int, default=20, help="Maximum records per source; 0 returns all (default 20)")
    common(a)
    a = sub.add_parser("cache-info", help="Show what is cached and how old it is (no network)")
    common(a)
    args = parser.parse_args(argv)
    if args.max_age_hours < 0:
        raise ValueError("--max-age-hours must be 0 or more")
    if args.command == "lookup":
        if args.limit < 0:
            raise ValueError("--limit must be 0 or more")
        return cmd_lookup(args)
    return cmd_cache_info(args)


def cli(entry):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    try:
        result = entry()
    except (ValueError, RuntimeError, OSError, ET.ParseError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    cli(main)
