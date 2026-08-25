#!/usr/bin/env python3
"""Regenerate index.html: fetch the 60-character roster and inline it into tools/template.html.

Usage:  python3 tools/build.py     (from the repo root)

Each character is hand-configured for a readable *vibe* -- the game is played by
asking "would they have worked at a Starbucks?", so the faces need personality,
not distinguishing physical traits.
"""
import json, os, re, time, urllib.parse, urllib.request

API = "https://api.dicebear.com/7.x/avataaars/svg"

# name, vibe (a note for me, not shipped), and deliberate styling
R = [
 ("Brantley", dict(top="shortFlat", clothing="collarAndSweater", clothesColor="65c9ff", hairColor="b58143", skinColor="ffdbb4", eyes="wink", eyebrows="upDown", mouth="twinkle")),
 ("Margot",   dict(top="bob", clothing="blazerAndSweater", clothesColor="262e33", hairColor="2c1b18", skinColor="edb98a", accessories="round", eyes="side", eyebrows="raisedExcited", mouth="serious")),
 ("Dev",      dict(top="shortCurly", clothing="hoodie", clothesColor="3c4f5c", hairColor="2c1b18", skinColor="d08b5b", accessories="prescription02", eyes="squint", mouth="smile")),
 ("Kaylee",   dict(top="curvy", clothing="graphicShirt", clothingGraphic="diamond", clothesColor="ff488e", hairColor="d6b370", skinColor="ffdbb4", eyes="hearts", eyebrows="raisedExcitedNatural", mouth="smile")),
 ("Bartholomew", dict(top="theCaesarAndSidePart", clothing="blazerAndShirt", clothesColor="25557c", hairColor="e8e1e1", skinColor="ffdbb4", facialHair="beardMedium", facialHairColor="e8e1e1", eyes="default", eyebrows="angryNatural", mouth="serious")),
 ("Priya",    dict(top="straight02", clothing="blazerAndShirt", clothesColor="929598", hairColor="2c1b18", skinColor="ae5d29", eyes="default", eyebrows="defaultNatural", mouth="smile")),
 ("Chad",     dict(top="shortFlat", clothing="shirtVNeck", clothesColor="ffffff", hairColor="b58143", skinColor="fd9841", eyes="squint", eyebrows="upDown", mouth="tongue")),
 ("Wren",     dict(top="bun", clothing="overall", clothesColor="a7ffc4", hairColor="724133", skinColor="edb98a", eyes="happy", eyebrows="defaultNatural", mouth="smile")),
 ("Marcus",   dict(top="shortWaved", clothing="shirtCrewNeck", clothesColor="262e33", hairColor="2c1b18", skinColor="614335", accessories="sunglasses", mouth="serious")),
 ("Tiffany",  dict(top="longButNotTooLong", clothing="shirtScoopNeck", clothesColor="ffafb9", hairColor="d6b370", skinColor="ffdbb4", eyes="wink", eyebrows="raisedExcited", mouth="twinkle")),
 ("Yusuf",    dict(top="shortRound", clothing="collarAndSweater", clothesColor="5199e4", hairColor="2c1b18", skinColor="d08b5b", facialHair="beardLight", facialHairColor="2c1b18", eyes="default", mouth="smile")),
 ("Birdie",   dict(top="frida", clothing="graphicShirt", clothingGraphic="hola", clothesColor="ffffb1", hairColor="2c1b18", skinColor="edb98a", eyes="happy", eyebrows="raisedExcitedNatural", mouth="tongue")),
 ("Grant",    dict(top="theCaesar", clothing="blazerAndShirt", clothesColor="3c4f5c", hairColor="4a312c", skinColor="ffdbb4", accessories="prescription01", eyes="default", eyebrows="flatNatural", mouth="serious")),
 ("Xiomara",  dict(top="curly", clothing="shirtScoopNeck", clothesColor="ff5c5c", hairColor="2c1b18", skinColor="ae5d29", eyes="side", eyebrows="raisedExcited", mouth="smile")),
 ("Kip",      dict(top="shortFlat", clothing="shirtCrewNeck", clothesColor="a7ffc4", hairColor="c93305", skinColor="ffdbb4", accessories="prescription02", eyes="surprised", eyebrows="sadConcerned", mouth="concerned")),
 ("Delphine", dict(top="straightAndStrand", clothing="blazerAndSweater", clothesColor="6c5b7b", hairColor="e8e1e1", skinColor="edb98a", accessories="round", eyes="side", mouth="serious")),
 ("Trevor",   dict(top="shaggyMullet", clothing="graphicShirt", clothingGraphic="bat", clothesColor="929598", hairColor="a55728", skinColor="ffdbb4", eyes="squint", eyebrows="angry", mouth="grimace")),
 ("Nkechi",   dict(top="dreads01", clothing="blazerAndShirt", clothesColor="ff488e", hairColor="2c1b18", skinColor="614335", eyes="default", eyebrows="raisedExcitedNatural", mouth="smile")),
 ("Sully",    dict(top="hat", clothing="shirtCrewNeck", clothesColor="3c4f5c", hatColor="ff5c5c", skinColor="fd9841", facialHair="beardMajestic", facialHairColor="a55728", eyes="default", mouth="serious")),
 ("Harper",   dict(top="bob", clothing="hoodie", clothesColor="b1e2ff", hairColor="b58143", skinColor="ffdbb4", eyes="happy", mouth="smile")),
 ("Bao",      dict(top="shortFlat", clothing="graphicShirt", clothingGraphic="pizza", clothesColor="ff6680", hairColor="2c1b18", skinColor="edb98a", eyes="wink", mouth="tongue")),
 ("Rosalind", dict(top="bun", clothing="collarAndSweater", clothesColor="ffffb1", hairColor="e8e1e1", skinColor="ffdbb4", accessories="prescription01", eyes="happy", eyebrows="sadConcernedNatural", mouth="smile")),
 ("Jaxon",    dict(top="shavedSides", clothing="hoodie", clothesColor="262e33", hairColor="2c1b18", skinColor="d08b5b", eyes="squint", eyebrows="angryNatural", mouth="serious")),
 ("Esme",     dict(top="miaWallace", clothing="shirtScoopNeck", clothesColor="262e33", hairColor="2c1b18", skinColor="edb98a", accessories="round", eyes="side", eyebrows="upDownNatural", mouth="serious")),
 ("Roman",    dict(top="shortWaved", clothing="blazerAndSweater", clothesColor="25557c", hairColor="2c1b18", skinColor="d08b5b", facialHair="moustacheFancy", facialHairColor="2c1b18", eyes="default", mouth="twinkle")),
 ("Clementine", dict(top="curvy", clothing="overall", clothesColor="ff488e", hairColor="c93305", skinColor="ffdbb4", eyes="happy", eyebrows="raisedExcitedNatural", mouth="smile")),
 ("Ike",      dict(top="winterHat04", clothing="collarAndSweater", clothesColor="a7ffc4", hatColor="25557c", skinColor="ae5d29", facialHair="beardLight", facialHairColor="2c1b18", eyes="default", mouth="smile")),
 ("Saoirse",  dict(top="longButNotTooLong", clothing="graphicShirt", clothingGraphic="bear", clothesColor="a7ffc4", hairColor="c93305", skinColor="ffdbb4", eyes="surprised", eyebrows="raisedExcited", mouth="disbelief")),
 ("Duke",     dict(top="hat", clothing="shirtCrewNeck", clothesColor="b58143", hatColor="262e33", skinColor="ffdbb4", facialHair="moustacheMagnum", facialHairColor="4a312c", eyes="squint", eyebrows="angry", mouth="serious")),
 ("Winnie",   dict(top="bob", clothing="collarAndSweater", clothesColor="ffafb9", hairColor="e8e1e1", skinColor="ffdbb4", accessories="prescription02", eyes="happy", mouth="smile")),
 ("Ravi",     dict(top="shortCurly", clothing="shirtVNeck", clothesColor="ff5c5c", hairColor="2c1b18", skinColor="d08b5b", eyes="default", eyebrows="upDown", mouth="twinkle")),
 ("Blair",    dict(top="straight01", clothing="blazerAndShirt", clothesColor="e6e6e6", hairColor="d6b370", skinColor="ffdbb4", eyes="side", eyebrows="raisedExcited", mouth="serious")),
 ("Otto",     dict(top="frizzle", clothing="hoodie", clothesColor="ffffb1", hairColor="a55728", skinColor="edb98a", accessories="kurt", eyes="squint", mouth="disbelief")),
 ("Lourdes",  dict(top="curly", clothing="shirtScoopNeck", clothesColor="6c5b7b", hairColor="2c1b18", skinColor="ae5d29", eyes="happy", eyebrows="defaultNatural", mouth="smile")),
 ("Cash",     dict(top="shortFlat", clothing="graphicShirt", clothingGraphic="skull", clothesColor="262e33", hairColor="2c1b18", skinColor="ffdbb4", accessories="sunglasses", facialHair="beardLight", facialHairColor="2c1b18", mouth="serious")),
 ("Ingrid",   dict(top="straight02", clothing="collarAndSweater", clothesColor="b1e2ff", hairColor="e8e1e1", skinColor="ffdbb4", eyes="default", eyebrows="flatNatural", mouth="concerned")),
 ("Malik",    dict(top="dreads02", clothing="hoodie", clothesColor="ff6680", hairColor="2c1b18", skinColor="614335", eyes="wink", mouth="smile")),
 ("Poppy",    dict(top="froBand", clothing="graphicShirt", clothingGraphic="deer", clothesColor="a7ffc4", hairColor="2c1b18", skinColor="d08b5b", eyes="hearts", eyebrows="raisedExcitedNatural", mouth="smile")),
 ("Hank",     dict(top="shortRound", clothing="overall", clothesColor="5199e4", hairColor="e8e1e1", skinColor="ffdbb4", facialHair="beardMajestic", facialHairColor="e8e1e1", eyes="default", eyebrows="flatNatural", mouth="serious")),
 ("Simone",   dict(top="bun", clothing="blazerAndSweater", clothesColor="262e33", hairColor="2c1b18", skinColor="614335", accessories="round", eyes="side", eyebrows="raisedExcited", mouth="serious")),
 ("Emilio",   dict(top="shortWaved", clothing="shirtCrewNeck", clothesColor="ff5c5c", hairColor="2c1b18", skinColor="d08b5b", facialHair="beardMedium", facialHairColor="2c1b18", eyes="happy", mouth="smile")),
 ("Greta",    dict(top="shavedSides", clothing="graphicShirt", clothingGraphic="cumbia", clothesColor="929598", hairColor="c93305", skinColor="edb98a", accessories="prescription01", eyes="squint", eyebrows="angryNatural", mouth="grimace")),
 ("Zane",     dict(top="frizzle", clothing="shirtVNeck", clothesColor="262e33", hairColor="c93305", skinColor="ffdbb4", accessories="wayfarers", mouth="twinkle")),
 ("Tallulah", dict(top="bigHair", clothing="shirtScoopNeck", clothesColor="ffffb1", hairColor="2c1b18", skinColor="edb98a", eyes="wink", eyebrows="raisedExcited", mouth="tongue")),
 ("Bruno",    dict(top="theCaesar", clothing="collarAndSweater", clothesColor="3c4f5c", hairColor="2c1b18", skinColor="ae5d29", facialHair="moustacheMagnum", facialHairColor="2c1b18", eyes="default", mouth="serious")),
 ("Anouk",    dict(top="straightAndStrand", clothing="blazerAndShirt", clothesColor="ffafb9", hairColor="d6b370", skinColor="ffdbb4", eyes="side", mouth="serious")),
 ("Cyrus",    dict(top="turban", clothing="blazerAndSweater", clothesColor="6c5b7b", hatColor="ffffb1", skinColor="d08b5b", facialHair="beardMedium", facialHairColor="2c1b18", eyes="default", mouth="smile")),
 ("Fern",     dict(top="shortCurly", clothing="overall", clothesColor="a7ffc4", hairColor="724133", skinColor="edb98a", accessories="prescription02", eyes="happy", mouth="smile")),
 ("Boone",    dict(top="hat", clothing="graphicShirt", clothingGraphic="deer", clothesColor="a55728", hatColor="3c4f5c", skinColor="fd9841", facialHair="beardLight", facialHairColor="b58143", eyes="squint", mouth="serious")),
 ("Mireille", dict(top="bob", clothing="blazerAndSweater", clothesColor="ff488e", hairColor="2c1b18", skinColor="edb98a", accessories="round", eyes="wink", eyebrows="upDown", mouth="twinkle")),
 ("Kofi",     dict(top="shortFlat", clothing="shirtCrewNeck", clothesColor="ffffb1", hairColor="2c1b18", skinColor="614335", eyes="happy", eyebrows="raisedExcitedNatural", mouth="smile")),
 ("Junie",    dict(top="curvy", clothing="hoodie", clothesColor="b1e2ff", hairColor="d6b370", skinColor="ffdbb4", eyes="surprised", eyebrows="sadConcerned", mouth="concerned")),
 ("Vance",    dict(top="straight01", clothing="blazerAndShirt", clothesColor="262e33", hairColor="4a312c", skinColor="ffdbb4", accessories="sunglasses", mouth="serious")),
 ("Thea",     dict(top="longButNotTooLong", clothing="collarAndSweater", clothesColor="a7ffc4", hairColor="724133", skinColor="edb98a", eyes="default", eyebrows="defaultNatural", mouth="smile")),
 ("Amos",     dict(top="winterHat1", clothing="hoodie", clothesColor="25557c", hatColor="ff5c5c", skinColor="d08b5b", facialHair="beardMedium", facialHairColor="4a312c", eyes="default", mouth="serious")),
 ("Lark",     dict(top="dreads", clothing="graphicShirt", clothingGraphic="diamond", clothesColor="ff6680", hairColor="c93305", skinColor="ffdbb4", eyes="hearts", mouth="smile")),
 ("Rocco",    dict(top="shortRound", clothing="shirtVNeck", clothesColor="929598", hairColor="2c1b18", skinColor="d08b5b", accessories="kurt", facialHair="moustacheFancy", facialHairColor="2c1b18", eyes="squint", mouth="twinkle")),
 ("Marisol",  dict(top="bigHair", clothing="shirtScoopNeck", clothesColor="ff5c5c", hairColor="2c1b18", skinColor="ae5d29", eyes="happy", eyebrows="raisedExcited", mouth="smile")),
 ("Fitz",     dict(top="sides", clothing="blazerAndShirt", clothesColor="b1e2ff", hairColor="b58143", skinColor="ffdbb4", accessories="prescription01", eyes="eyeRoll", eyebrows="upDown", mouth="disbelief")),
 ("Noor",     dict(top="hijab", clothing="blazerAndSweater", clothesColor="6c5b7b", hatColor="ff488e", skinColor="d08b5b", eyes="default", eyebrows="raisedExcitedNatural", mouth="smile")),
]

assert len(R) == 60, len(R)
assert len({n for n, _ in R}) == 60, "duplicate names"


def fetch(name, opts, tries=5):
    q = dict(opts)
    q["seed"] = name
    # force the deliberate choices to actually render
    q["topProbability"] = "100"
    q["accessoriesProbability"] = "100" if "accessories" in opts else "0"
    q["facialHairProbability"] = "100" if "facialHair" in opts else "0"
    url = API + "?" + urllib.parse.urlencode(q)
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                body = r.read().decode()
            if body.strip().startswith("<svg"):
                return body
            last = "not svg: " + body[:120]
        except Exception as e:  # noqa: BLE001
            last = repr(e)
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{name}: {last}")


def slim(svg):
    svg = re.sub(r"<metadata.*?</metadata>", "", svg, flags=re.S)
    svg = re.sub(r"\s+", " ", svg)
    return svg.strip()


out = {}
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

for i, (name, opts) in enumerate(R, 1):
    out[name] = slim(fetch(name, opts))
    print(f"{i:>2}/60 {name:<12} {len(out[name]):>6}b", flush=True)
    time.sleep(0.35)

tpl = open(os.path.join(HERE, "template.html")).read()
blob = json.dumps(out, separators=(",", ":")).replace("</", "<\\/")  # never close the host <script>
assert "/*FACES*/" in tpl, "template lost its /*FACES*/ marker"
dest = os.path.join(ROOT, "index.html")
open(dest, "w").write(tpl.replace("/*FACES*/", blob))
print(f"\nwrote {dest} ({len(open(dest).read())//1024} KB, 60 faces)")
