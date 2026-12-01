"""Netlify build step: run NLTK and spaCy over the reviews and write static files into site/."""
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SITE = ROOT / "site"
NLTK_DIR = ROOT / ".nltk_data"
PACKAGES = {"punkt_tab": "tokenizers", "stopwords": "corpora", "vader_lexicon": "sentiment"}
FILES = {"amazon": "amazon_cells_labelled.txt", "imdb": "imdb_labelled.txt", "yelp": "yelp_labelled.txt"}


def nltk_data():
    import nltk

    nltk.data.path.insert(0, str(NLTK_DIR))
    for package, folder in PACKAGES.items():
        if not (NLTK_DIR / folder / package).exists() and not (NLTK_DIR / folder / f"{package}.zip").exists():
            if not nltk.download(package, download_dir=str(NLTK_DIR), quiet=True):
                raise SystemExit(f"Could not download NLTK package {package}")


def load_reviews():
    reviews = []
    for source, name in FILES.items():
        # Split on "\n" only: some sentences contain other Unicode line separators.
        for line in (ROOT / "data" / "reviews" / name).read_text(encoding="utf-8").split("\n"):
            if "\t" not in line:
                continue
            text, label = line.rsplit("\t", 1)
            reviews.append({"id": len(reviews), "source": source, "text": text.strip(), "label": int(label)})
    return reviews


def zip_nltk_data(target):
    """Only the three packages the browser needs."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(NLTK_DIR.rglob("*")):
            relative = path.relative_to(NLTK_DIR)
            if path.is_file() and path.suffix != ".zip":
                # The browser only analyses English.
                if relative.parts[:2] == ("tokenizers", "punkt_tab") and relative.parts[2:3] not in ((), ("english",)):
                    continue
                archive.write(path, relative.as_posix())
        # Some packages stay zipped after download. VADER is always read through its zip path, so ship that
        # zip even where the downloader also unpacked it (it does on Netlify's Linux build).
        for zipped in NLTK_DIR.rglob("*.zip"):
            if zipped.name == "vader_lexicon.zip" or not zipped.with_suffix("").is_dir():
                archive.write(zipped, zipped.relative_to(NLTK_DIR).as_posix())


def team():
    agents = []
    for path in sorted((ROOT / ".claude" / "agents").glob("*.md")):
        _, front, body = path.read_text(encoding="utf-8").split("---", 2)
        info, skills = {}, []
        for line in front.strip().splitlines():
            if line.startswith("  - "):
                skills.append(line[4:].strip())
            elif ":" in line:
                key, value = line.split(":", 1)
                info[key] = value.strip()
        lines = body.strip().splitlines()
        personality = next((l.split("**Personality:**")[1].strip() for l in lines if "**Personality:**" in l), "")
        notes = sorted(p.name for p in (ROOT / "knowledge" / info["name"]).glob("*.md"))
        agents.append({"agent": info["name"], "name": lines[0].lstrip("# ").split(" (")[0],
                       "model": info["model"], "job": info["description"], "personality": personality,
                       "skills": skills, "knowledge": notes})
    runs_file = ROOT / "docs" / "agent-runs.json"
    runs = json.loads(runs_file.read_text(encoding="utf-8")) if runs_file.exists() else []
    return {"agents": agents, "runs": runs}


def write(name, value):
    (SITE / "data" / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main():
    nltk_data()
    from nlp import nltk_part, spacy_part

    (SITE / "data").mkdir(parents=True, exist_ok=True)
    (SITE / "py").mkdir(parents=True, exist_ok=True)
    reviews = load_reviews()
    print(f"Loaded {len(reviews)} review sentences")
    write("nltk.json", nltk_part.analyze_reviews(reviews))
    print("NLTK done")
    write("spacy.json", spacy_part.analyze_reviews(reviews))
    print("spaCy done")
    write("team.json", team())
    zip_nltk_data(SITE / "data" / "nltk_data.zip")
    shutil.copyfile(ROOT / "nlp" / "live_nltk.py", SITE / "py" / "live_nltk.py")
    print("Site data written to", SITE / "data")


if __name__ == "__main__":
    main()
