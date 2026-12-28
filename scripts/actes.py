#!/usr/bin/env python3
"""Images des actes (demande Pillow).

  python3 scripts/actes.py ajouter DOSSIER   # range des images pleine définition nommées <clé>.jpg
  python3 scripts/actes.py cles              # liste les actes lus sans image, avec leur clé
  python3 scripts/actes.py site              # versions allégées pour l'Explorateur (après build.py)

Originaux dans documents/actes/, index dans data/actes.json (source -> fichiers).
La clé vient de la source (voir cle()). Une seconde page s'appelle <clé>__2, etc.
"""
import base64, hashlib, io, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORIG, INDEX, SITE = ROOT / "documents/actes", ROOT / "data/actes.json", ROOT / "site/explorateur/actes"
sources = lambda: json.loads((ROOT / "data/sources.json").read_text("utf-8"))


def cle(s):
    """Un nom de fichier stable tiré du lien de la source. Ajouter ici les sites que l'on utilise souvent."""
    u = s.get("about") or ""
    if not u:
        return None
    if m := re.search(r"geneanet\.org/registres/view/(\d+)/(\d+)", u):
        return f"gn_{m[1]}_{m[2]}"
    if m := re.search(r"geneanet\.org/archives/actes/view\?idacte=(\d+)", u):
        return f"gn_acte_{m[1]}"
    if m := re.search(r"geneanet\.org/media/public/.*-(\d+)$", u):
        return f"media_{m[1]}"
    if m := re.search(r"\.fr/ark:/\d+/([\w.]+)/dao\w*/\d+/(\d+)", u):     # beaucoup d'Archives départementales
        return f"ad_{m[1]}_{m[2]}"
    if m := re.search(r"familysearch\.org/ark:/61903/3:1:([\w-]+)", u):
        return f"fs_{m[1]}"
    # Un même lien peut couvrir plusieurs vues : le numéro de vue du titre les distingue
    vue = re.search(r"vues? (\d+)", s.get("title", ""))
    return "a_" + hashlib.sha1(u.encode()).hexdigest()[:12] + (f"_{vue[1]}" if vue else "")


def ajouter(dossier):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 200_000_000
    index = json.loads(INDEX.read_text("utf-8")) if INDEX.exists() else {}
    par_cle = {}
    for s in sources():
        if s["type"] == "record" and s["read"]:
            # <id de source>.jpg marche aussi (S12.jpg), pour les sites sans lien ou dont l'adresse ne donne rien de stable
            for k in filter(None, (cle(s), s["id"])):
                par_cle.setdefault(k, []).append(s["id"])
    ORIG.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(dossier).glob("*.jpg")):
        k = f.stem.split("__")[0]
        if k not in par_cle:
            print("Aucune source pour", f.name)
            continue
        im, buf = Image.open(f), io.BytesIO()
        im.save(buf, "WEBP", quality=80, method=6)
        # WebP seulement s'il est nettement plus léger : sinon on garde le fichier du site tel quel
        webp = len(buf.getvalue()) < 0.8 * f.stat().st_size
        nom = f.stem + (".webp" if webp else ".jpg")
        if webp:
            (ORIG / nom).write_bytes(buf.getvalue())
        else:
            shutil.copyfile(f, ORIG / nom)
        for i in par_cle[k]:
            index[i] = sorted(set(index.get(i, [])) | {nom})
    INDEX.write_text("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in sorted(index.items(), key=lambda x: int(x[0][1:]))) + "\n}\n", "utf-8")
    print(f"{len(index)} sources avec image, {sum(f.stat().st_size for f in ORIG.iterdir()) / 1e6:.0f} Mo d'originaux")


def site():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = 200_000_000
    voulus = {f for p in json.loads((ROOT / "site/explorateur/personnes.json").read_text("utf-8"))
              for s in p.get("src", []) if len(s) > 2 for f in s[2]}
    fichiers = {f.stem: f for f in ORIG.iterdir()}
    SITE.mkdir(exist_ok=True)
    # Les vignettes tiennent dans un seul fichier : une page publiée est limitée à 512 fichiers.
    vignettes = {}
    for stem in sorted(voulus):
        if stem not in fichiers:
            print("Image absente de documents/actes :", stem)
            continue
        grand = SITE / f"{stem}.webp"
        im = Image.open(fichiers[stem])
        im = im.convert("L" if im.mode == "L" else "RGB")
        if not grand.exists():
            v = im.copy()
            v.thumbnail((2600, 2600), Image.LANCZOS)
            v.save(grand, "WEBP", quality=68, method=6)
        im.thumbnail((300, 300), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=55, method=6)
        vignettes[stem] = base64.b64encode(buf.getvalue()).decode()
    (SITE.parent / "vignettes.json").write_text("{\n" + ",\n".join(f'"{k}":"{v}"' for k, v in vignettes.items()) + "\n}\n", "utf-8")
    print(f"{len(voulus)} actes dans l'Explorateur, {sum(f.stat().st_size for f in SITE.iterdir()) / 1e6:.0f} Mo")


def cles():
    index = json.loads(INDEX.read_text("utf-8")) if INDEX.exists() else {}
    for s in sources():
        if s["type"] == "record" and s["read"] and s["id"] not in index:
            print(s["id"], cle(s), s.get("about"))


if __name__ == "__main__":
    {"ajouter": ajouter, "site": site, "cles": cles}[sys.argv[1]](*sys.argv[2:])
