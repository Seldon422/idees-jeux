"""Met à jour depuis Steam, pour chaque jeu de recommendations.json :
- img/<appid>.jpg : la jaquette (header), si elle manque ;
- reviews.json : l'avis positif et l'avis négatif les plus utiles de l'année (français, sinon anglais).
Un échec sur un jeu n'arrête pas les autres ; les avis déjà connus sont conservés."""
import json, pathlib, re, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "img"
REV = ROOT / "reviews.json"
UA = {"User-Agent": "idees-jeux/1.0", "Accept-Language": "fr-FR,fr;q=0.9"}
MAX = 600  # caractères gardés par avis


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def clean(text):
    text = re.sub(r"\[/?[a-z0-9*]+(=[^\]]*)?\]", "", text, flags=re.I)  # BBCode
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) <= MAX:
        return text
    cut = text[:MAX].rsplit(" ", 1)[0]
    return (cut if len(cut) > MAX * 0.8 else text[:MAX]) + "…"


def best_review(appid, kind):
    # API publique (sans clé) IUserReviewsService/GetAppReviews : remplace /appreviews, coupé le 22 oct. 2026
    for lang in ("french", "english"):
        q = urllib.parse.urlencode({"appid": appid, "filter": 0, "day_range": 365, "languages[0]": lang,
                                    "review_type": 1 if kind == "positive" else 2, "purchase_type": 1,
                                    "num_per_page": 5})
        data = json.loads(get(f"https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?{q}"))
        data = data.get("response", data)
        for r in data.get("reviews", []):
            text = clean(r.get("review", ""))
            if len(text) >= 20:
                a = r.get("author", {})
                return {"text": text, "votes": r.get("votes_up", 0), "lang": lang,
                        "hours": round(a.get("playtime_at_review", 0) / 60, 1),
                        "url": f"https://steamcommunity.com/profiles/{a.get('steamid')}/recommended/{appid}/"}
        time.sleep(1.5)
    return None


games = json.loads((ROOT / "recommendations.json").read_text(encoding="utf-8"))["games"]
IMG.mkdir(exist_ok=True)
reviews = json.loads(REV.read_text(encoding="utf-8")) if REV.exists() else {}
for g in games:
    appid = g.get("appid")
    if not appid:
        continue
    name = g["title"]
    if not (IMG / f"{appid}.jpg").exists():
        try:
            info = json.loads(get(f"https://store.steampowered.com/api/appdetails?appids={appid}&filters=basic"))
            img = get(info[str(appid)]["data"]["header_image"])
            if not img.startswith(b"\xff\xd8"):
                raise ValueError("pas un JPEG")
            (IMG / f"{appid}.jpg").write_bytes(img)
            print(f"jaquette OK  {appid} {name}")
        except Exception as e:
            print(f"jaquette KO  {appid} {name}: {e}")
        time.sleep(1)
    entry = reviews.get(str(appid), {})
    for key, kind in (("pos", "positive"), ("neg", "negative")):
        try:
            r = best_review(appid, kind)
            if r:
                entry[key] = r
            print(f"avis {key} {'OK' if r else 'aucun'}  {appid} {name}")
        except Exception as e:
            print(f"avis {key} KO  {appid} {name}: {e}")
        time.sleep(1.5)
    if entry:
        reviews[str(appid)] = entry
REV.write_text(json.dumps(reviews, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"{len(reviews)} jeux avec avis dans reviews.json")
