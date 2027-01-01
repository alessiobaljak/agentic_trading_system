"""Gli annunci pubblici di Binance: elenco completo (sezione, codice, titolo, ora di pubblicazione) e testo di quelli che servono alle idee in coda.
Nessun prezzo. Uso: python3 annunci.py   (riprendibile). Esce in grezzi/annunci/elenco.jsonl e testi_fino_2024.jsonl, testi_chiuso.jsonl"""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
try:
    from research.dati_nuovi import comune as c
except ImportError:                          # lanciato dalla sua cartella
    import comune as c

OUT = c.GREZZI / "annunci"
LISTA = "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId={s}&pageNo={p}&pageSize=50"
TESTO = "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode={k}"
SEZIONI = {48: "quotazioni", 49: "notizie", 51: "interfaccia", 93: "attivita", 128: "regali", 157: "manutenzione", 161: "rimozioni"}
# i titoli di cui serve il testo, per gruppo di idee (le altre restano solo titolo)
SERVE = {
    "garanzia": r"collateral|haircut|portfolio margin|multi-assets",
    "leva": r"leverage|margin tier",
    "margine": r"\bmargin\b|borrow",
    "regalo": r"airdrop|snapshot|distribut",
    "passo": r"tick size|price precision|minimum price",
    "chiusura": r"delist|remov|cease|discontinu|settle",
    "quotazione": r"will (list|launch|add)|lists |perpetual",
    "rete": r"hard fork|network upgrade|token swap|rebrand|migration",
    "lancio": r"launchpool|launchpad|megadrop|hodler",          # mancavano alla prova 358 (1° gennaio 2027, sera)
}
RE = {k: re.compile(v, re.I) for k, v in SERVE.items()}
passo = c.Passo(0.12)


def testo_di(corpo):
    """Dal corpo (albero in JSON, o HTML nei più vecchi) al testo semplice, una riga per blocco."""
    try:
        albero = json.loads(corpo)
    except Exception:
        return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", "\n", corpo or ""))
    out = []

    def giu(n):
        if isinstance(n, dict):
            if n.get("node") == "text":
                out.append(n.get("text", ""))
            for x in n.get("child") or []:
                giu(x)
            if n.get("tag") in ("p", "li", "tr", "h1", "h2", "h3", "h4", "br", "div"):
                out.append("\n")
            elif n.get("tag") in ("td", "th"):
                out.append(" | ")
    giu(albero)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\xa0]+", " ", "".join(out))).strip()


def elenco():
    f = OUT / "elenco.jsonl"
    if f.exists():
        return [{**x, "gruppi": [k for k, r in RE.items() if r.search(x["titolo"])]} for x in map(json.loads, f.read_text(encoding="utf-8").splitlines())]
    tutti = []
    for s, nome in SEZIONI.items():
        p, tot, n = 1, 1, 0
        while (p - 1) * 50 < tot:
            cat = c.js(LISTA.format(s=s, p=p), passo)["data"]["catalogs"][0]
            tot = int(cat["total"])
            if not cat["articles"]:
                break
            for a in cat["articles"]:
                tutti.append({"sezione": nome, "id": a["id"], "codice": a["code"], "titolo": a["title"], "ms": a["releaseDate"], "gruppi": [k for k, r in RE.items() if r.search(a["title"])]})
                n += 1
            p += 1
        print(nome, n, "dichiarati", tot, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in tutti) + "\n", encoding="utf-8")
    return tutti


def main():
    tutti = elenco()
    voluti = {x["codice"]: x for x in tutti if x["gruppi"] and x["sezione"] != "attivita"}
    fatti = set()
    for p in ("fino_2024", "chiuso"):
        f = OUT / f"testi_{p}.jsonl"
        if f.exists():
            fatti |= {json.loads(r)["codice"] for r in f.read_text(encoding="utf-8").splitlines() if r.strip()}
    da = [x for k, x in voluti.items() if k not in fatti]
    print("testi che servono", len(voluti), "già fatti", len(fatti), flush=True)
    mani = {p: open(OUT / f"testi_{p}.jsonl", "a", encoding="utf-8") for p in ("fino_2024", "chiuso")}

    def uno(x):
        try:
            d = c.js(TESTO.format(k=x["codice"]), passo)
            d = (d or {}).get("data") or {}
            return {**x, "testo": testo_di(d.get("body")), "ultima_modifica": d.get("lastUpdateTime"), "pubblicato": d.get("publishDate")}
        except Exception as e:  # si riprova al prossimo giro
            return {"errore": str(e)[:160], **x}
    errori = 0
    with ThreadPoolExecutor(3) as ex:
        for n, r in enumerate(ex.map(uno, da), 1):
            if "errore" in r:
                errori += 1
            else:
                h = mani[c.parte(c.giorno(r["ms"]))]
                h.write(json.dumps(r, ensure_ascii=False) + "\n")
            if n % 500 == 0:
                [h.flush() for h in mani.values()]
                print(n, "di", len(da), "errori", errori, flush=True)
    print("fine; errori", errori, flush=True)


if __name__ == "__main__":
    sys.exit(main())
