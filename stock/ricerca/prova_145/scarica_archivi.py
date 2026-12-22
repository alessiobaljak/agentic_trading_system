"""Scarica le copie di DIX.csv salvate dall'archivio del web portoghese (arquivo.pt) e cerca copie in Common Crawl."""
import gzip, io, json, time, urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
COPIE = QUI / "dati" / "copie"


def get(url, headers=None, t=90):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research", **(headers or {})}), timeout=t).read()


indice = [v for v in json.loads((COPIE / "indice.json").read_text()) if v["repo"] not in ("arquivo.pt", "commoncrawl")]
for ts in ("20201203232000", "20230805060729", "20231101085203", "20240828202913", "20251014220437"):
    try:
        b = get(f"https://arquivo.pt/noFrame/replay/{ts}id_/https://squeezemetrics.com/monitor/static/DIX.csv")
        (COPIE / f"arq_{ts}.csv").write_bytes(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b)
        indice.append({"file": f"arq_{ts}.csv", "repo": "arquivo.pt", "path": ts, "salvato_il": ts})
        print(ts, len(b))
    except Exception as e:
        print(ts, "errore", e)
lista = json.loads(get("https://index.commoncrawl.org/collinfo.json"))
crawl = [c["id"] for c in lista if "CC-MAIN-2018" <= c["id"][:12] <= "CC-MAIN-2022"]
trovate, errori = [], 0
for cid in sorted(crawl):
    try:
        r = get(f"https://index.commoncrawl.org/{cid}-index?url=squeezemetrics.com/monitor/*&output=json", t=60).decode()
        for riga in r.splitlines():
            x = json.loads(riga)
            trovate.append({"crawl": cid, **x})
    except urllib.error.HTTPError as e:
        if e.code != 404:
            errori += 1
    except Exception:
        errori += 1
    time.sleep(1.5)
(COPIE / "commoncrawl.json").write_text(json.dumps(trovate, indent=1))
print("crawl controllati", len(crawl), "catture", len(trovate), "errori", errori)
for x in trovate:
    print(x["timestamp"], x.get("status"), x["url"])
for x in trovate:
    if x["url"].lower().endswith("dix.csv") and x.get("status") == "200":
        o, l = int(x["offset"]), int(x["length"])
        try:
            raw = gzip.decompress(get("https://data.commoncrawl.org/" + x["filename"], {"Range": f"bytes={o}-{o+l-1}"}))
            corpo = raw.split(b"\r\n\r\n", 2)[2]
            (COPIE / f"cc_{x['timestamp']}.csv").write_bytes(corpo.strip())
            indice.append({"file": f"cc_{x['timestamp']}.csv", "repo": "commoncrawl", "path": x["timestamp"], "salvato_il": x["timestamp"]})
        except Exception as e:
            print("cc errore", e)
(COPIE / "indice.json").write_text(json.dumps(indice, indent=1))
