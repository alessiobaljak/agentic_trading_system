"""Prova 210: estrae dai documenti le frasi su tetto, scadenze e precedenza. Uso: python3 -m stock.ricerca.prova_210.cerca NOME ..."""
import glob, re, sys
from stock.ricerca.prova_210.scarica import D

M = "(?:January|February|March|April|May|June|July|August|September|October|November|December)"
R = {"tetto": r"(?:upper limit(?: on the exchange ratio)?|maximum exchange ratio|limit) (?:of|to|is) (?:an aggregate of )?\d+\.\d{3,4}",
     "scad": rf"(?:will expire|expire|expiration|extended)[^.;]{{0,90}}?\b{M} ?\d{{1,2}}, ?20\d\d",
     "disp": r"(?:fewer|less) than 100 shares",
     "sconto": r"you will (?:receive|be entitled to receive) (?:approximately )?\$\s?\d+\.\d\d of"}

if __name__ == "__main__":
    for n in sys.argv[1:]:
        print("==", n)
        visti = {}
        for f in sorted(glob.glob(str(D / "sec" / f"{n}_*.txt"))):
            t = re.sub(r"\s+", " ", open(f).read())
            data = f.split(f"{n}_")[1][:10]
            for k, p in R.items():
                for m in re.finditer(p, t, re.I):
                    g = m.group(0)
                    if k == "tetto":
                        chiave = (k, re.findall(r"\d+\.\d+", g)[-1])
                    elif k == "scad":
                        chiave = (k, re.findall(rf"{M} ?\d{{1,2}}, ?20\d\d", g, re.I)[-1].lower().replace(" ", ""))
                    elif k == "sconto":
                        chiave = (k, re.findall(r"\d+\.\d\d", g)[0])
                    else:
                        chiave = (k, "")
                    visti.setdefault(chiave, data)
        for (k, v), d in sorted(visti.items(), key=lambda x: (x[0][0], x[1])):
            print(f"  {k} {v} [{d}]")
