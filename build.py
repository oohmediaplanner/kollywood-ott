import json, os, datetime, urllib.request, urllib.parse

KEY = os.environ["TMDB_API_KEY"]
PAGES = 5  # about 100 titles each for movies and series

def get(path, **params):
    params["api_key"] = KEY
    url = f"https://api.themoviedb.org/3/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)

def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

def catalog(tmdb_type, stremio_type, date_field):
    today = datetime.date.today().isoformat()
    metas = []
    for page in range(1, PAGES + 1):
        data = get(f"discover/{tmdb_type}", with_original_language="ta",
                   watch_region="IN", with_watch_monetization_types="flatrate|free|ads",
                   sort_by=f"{date_field}.desc", page=page,
                   **{f"{date_field}.lte": today})
        for item in data["results"]:
            imdb = get(f"{tmdb_type}/{item['id']}/external_ids").get("imdb_id")
            if not imdb or not item.get("poster_path"):
                continue
            metas.append({
                "id": imdb,
                "type": stremio_type,
                "name": item.get("title") or item.get("name"),
                "poster": "https://image.tmdb.org/t/p/w500" + item["poster_path"],
                "description": item.get("overview", ""),
            })
        if page >= data["total_pages"]:
            break
    if not metas:
        raise SystemExit(f"No {stremio_type} results; keeping the old site")
    save(f"site/catalog/{stremio_type}/kw-new-{stremio_type}.json", {"metas": metas})
    print(stremio_type, len(metas))

catalog("movie", "movie", "primary_release_date")
catalog("tv", "series", "first_air_date")

save("site/manifest.json", {
    "id": "community.accesskollywood.newtitles",
    "version": "1.0.0",
    "name": "Access Kollywood",
    "description": "New Tamil movies and series streaming in India. Data from TMDB.",
    "resources": ["catalog"],
    "types": ["movie", "series"],
    "idPrefixes": ["tt"],
    "catalogs": [
        {"type": "movie", "id": "kw-new-movie", "name": "Access Kollywood"},
        {"type": "series", "id": "kw-new-series", "name": "Access Kollywood"},
    ],
})
