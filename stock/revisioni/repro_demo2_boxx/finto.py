"""Alpaca finto esteso: per ogni (giorno, simbolo) si sceglie come va l'ordine. Il giro passa da avvia.principale (come sulla macchina), Firebase finto."""
import sys, json, warnings, os
warnings.simplefilter("ignore")
sys.path.insert(0, os.environ.get("RADICE_PROVA", str(__import__("pathlib").Path(__file__).resolve().parents[3])))
from decimal import Decimal
from pathlib import Path
import tempfile
import pandas as pd
from stock.demo2 import esegui as E
from stock.demo2.macchina import avvia as V
from stock.demo2.test_esegui import SessioneFinta, Risposta
E.scarica_dati = lambda: {"errori": {}}          # il calendario pubblicato basta alla 20
V.E.scarica_dati = E.scarica_dati
V.time.sleep = lambda x: None

class S(SessioneFinta):
    """come[(giorno, simbolo)]: 'rifiuta' (403), 'perso' (arriva, risposta persa), 'mai' (non arriva), ('parziale_chiuso', frazione), ('parziale_aperto', frazione), 'aperto'"""
    def __init__(s, *a, **k):
        super().__init__(*a, **k); s.come = {}; s.scade = True; s.rompi_get_ordine = set()
    def get(s, url, params=None, timeout=None, allow_redirects=True):
        p = url.split("alpaca.markets", 1)[1]
        if p == "/v2/orders" and params.get("status") == "open":
            sim = set(params["symbols"].split(","))
            return Risposta(200, s.aperti + [o for o in s.ordini.values() if o["status"] not in E.TERMINALI and o["symbol"] in sim])
        if p.startswith("/v2/orders/"):
            o = s.ordini[p.rsplit("/", 1)[1]]
            if (s.giorno, o["symbol"]) in s.rompi_get_ordine: raise TimeoutError("lettura dell'ordine persa")
        return super().get(url, params, timeout, allow_redirects)
    def _in_parte(s, o, f, stato):
        q = (Decimal(o["qty"]) * Decimal(str(f))).quantize(Decimal("0.0001")); segno = 1 if o["side"] == "buy" else -1
        fatto = Decimal(o["filled_qty"])
        s.pos[o["symbol"]] = s.pos.get(o["symbol"], Decimal(0)) + segno * (q - fatto)
        s.contante -= segno * float(q - fatto) * s.prezzi[o["symbol"]]
        o.update(status=stato, filled_qty=str(q), filled_avg_price=str(s.prezzi[o["symbol"]]))
    def post(s, url, json=None, timeout=None, allow_redirects=True):
        c = s.come.get((s.giorno, json["symbol"]), "ok")
        if c == "rifiuta":
            s.chiamate.append(("POST", url, {**json, "_": "rifiutato"})); return Risposta(403, {"message": "rifiutato"})
        if c == "mai":
            s.chiamate.append(("POST", url, {**json, "_": "non arrivato"})); raise TimeoutError("non arrivato")
        if c == "ok": return super().post(url, json, timeout, allow_redirects)
        s.chiamate.append(("POST", url, json)); oid = f"o{len(s.ordini)+1}"
        s.ordini[oid] = o = {**json, "id": oid, "status": "accepted", "filled_qty": "0", "filled_avg_price": None}
        if c == "perso": s._applica(o); raise TimeoutError("risposta persa")
        if c[0] == "parziale_chiuso": s._in_parte(o, c[1], "canceled")
        if c[0] == "parziale_aperto": s._in_parte(o, c[1], "partially_filled")
        if c == "scartato": o.update(status="rejected")
        return Risposta(200, {**json, "id": oid, "status": "new"})
    def fine_giorno(s, esito="expired"):
        for o in s.ordini.values():
            if o["status"] not in E.TERMINALI:
                if esito == "filled": s._in_parte(o, 1, "filled")
                elif esito: o["status"] = esito

class Mondo:
    def __init__(m, parti=None, pos=None, prezzi=None, stato=None):
        m.dir = Path(tempfile.mkdtemp()); (m.dir/"stato").mkdir(); (m.dir/"cred").mkdir()
        m.c = m.dir/"stato"
        m.s = S(ora="15:33:00", giorno="2027-01-04", prezzi={"SPY": 723.0, "IEF": 89.7, "BOXX": 119.7, **(prezzi or {})})
        base = {x: {"simbolo": y, "capitale_iniziale": 10_000.0, "contanti": 9_700.0, "quote": 0.0, "interessi_pagati": 5.0} for x, y in E.STRATEGIE.items()}
        base["20-vigilia"].update(quote=27.1539, contanti=-9820.0)       # come dice il conto il 31/12: 27,1539 SPY, tutti della 20
        for k, v in (parti or {}).items(): base[k].update(v)
        m.s.pos = {"SPY": sum(Decimal(str(base[x]["quote"])) for x in E.di("SPY")), "IEF": sum(Decimal(str(base[x]["quote"])) for x in E.di("IEF"))}
        m.s.pos.update({k: Decimal(str(v)) for k, v in (pos or {}).items()})
        st = {"creato": "x", "capitale_iniziale_conto": 100_000.0, "parti": base, "pesi": {"20-vigilia": 1.0}, "decisioni_56": {}, "in_volo": {},
              "giri": {"2026-12-30": {}, "2026-12-31": {}}, "impronta_conto": E.impronta_conto("PA2SECONDO"), "interessi_fino_al": "2026-12-31", **(stato or {})}
        (m.c/"stato.json").write_text(json.dumps(st))
        E.scrivi_giornale([{"data": "2026-12-31", "ora_ny": "15:33:06", "simbolo": "SPY", "pesi": "20=1|50=0|56=0|96=0", "quote_volute": "20=27.1539|50=0|56=0|96=0", "ordine": "sell 27.6471",
            "id_ordine": "x1", "prezzo_riferimento": "723.1", "prezzo_eseguito": "723.0885", "quantita_eseguita": "27.6471", "stato": "filled", "valore_conto": "99529.49"}], m.c/"giornale.csv")
        m.fb = {}
    def valore20(m):
        return E.valore_parte(m.p20(), m.s.prezzi["SPY"], m.s.prezzi["BOXX"])
    def stato(m): return json.loads((m.c/"stato.json").read_text())
    def p20(m): return m.stato()["parti"]["20-vigilia"]
    def giro(m, giorno=None, ora="15:33:00", zitto=True):
        if giorno: m.s.giorno = giorno
        m.s.ora = ora; n = len(m.s.chiamate)
        m.s.valore = 100_000.0
        os.environ["STATE_DIRECTORY"], os.environ["CREDENTIALS_DIRECTORY"] = str(m.c), str(m.dir/"cred")
        import io, contextlib
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            usc = V.principale([], cliente=E.Alpaca(m.s), scrivi=lambda d, c, u: m.fb.update(d))
        m.testo = b.getvalue()
        if not zitto: print(m.testo)
        post = [(x[2]["symbol"], x[2]["side"], x[2]["qty"], x[2].get("_", "")) for x in m.s.chiamate[n:] if x[0] == "POST"]
        es = json.loads((m.c/"ultimo_giro.json").read_text())
        return usc, es["esito"], post
    def riassunto(m, r, dove=""):
        p = m.p20(); al = m.fb.get("allarmi/demo2"); pag = m.fb.get("demo2") or {}
        v = next((x for x in pag.get("parti", []) if x["numero"] == 20), {})
        print(f"[{dove} {m.s.giorno} {m.s.ora[:5]}] uscita {r[0]} {r[1]}; ordini {r[2]}")
        print(f"    20: SPY {p['quote']:.4f}, BOXX {E.fermi(p):.4f}, contanti {p['contanti']:.2f}, valore {m.valore20():.2f}; conto: " + ", ".join(f"{k} {v}" for k, v in m.s.pos.items() if v)
              + f"; in volo {list(m.stato()['in_volo'])}; giri {max(m.stato()['giri'])}")
        print(f"    pagina: valore {v.get('valore')}, fondo {v.get('fondo')}; allarme: {(al or {}).get('testo')}")
        print("    giornale oggi: " + "; ".join(f"{x['simbolo']} {x['ordine']} [{x['stato'][:60]}]" for x in E.leggi_giornale(m.c/"giornale.csv") if x["data"] == m.s.giorno))
