"""Chiusura della 20 (2/1/2027) con CHIUSE e PARCHEGGIANO veri, giro intero della macchina (avvia.principale), Alpaca e Firebase finti: python3 -W ignore casi.py [nome...]"""
import sys
from decimal import Decimal
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repro_demo2_boxx"))
from finto import E, V, Mondo, S, pd  # noqa: E402

E.ATTESA_ESECUZIONE_S, E.PASSO_ATTESA_S = 0.002, 0.001          # l'attesa vera (60 s) e' nel valore di partenza di giro(): qui si accorcia
assert set(E.CHIUSE) == set(E.STRATEGIE) and E.PARCHEGGIANO == ("20-vigilia",)
SPY0 = Decimal("27.1539")
DOPO = [str(x.date()) for x in E.giorni_borsa(pd.Timestamp("2027-01-05").date(), pd.Timestamp("2027-02-10").date())]      # tutti i giorni di borsa: dentro ci sono l'entrata dell'8/1 e l'uscita del 25/1 della regola


def dice(titolo): print(f"\n=== {titolo}")


def coda(m, giorni=DOPO, fine="expired", atteso_vuoto=True):
    """I giorni dopo: due orari al giorno; stampa solo quelli con ordini, allarmi o esiti diversi da fatto."""
    for g in giorni:
        m.s.fine_giorno(fine); m.s.come = {k: v for k, v in m.s.come.items() if k[0] >= g}
        for ora in ("15:33:00", "15:43:00"):
            r = m.giro(g, ora)
            if r[2] or r[1] not in ("fatto", "gia_fatto") or m.fb.get("allarmi/demo2"):
                m.riassunto(r, "dopo")
    p = m.p20()
    print(f"    fine: conto {dict(m.s.pos)}, 20 SPY {p['quote']} BOXX {E.fermi(p)} contanti {p['contanti']:.2f}, in volo {list(m.stato()['in_volo'])}, allarme {m.fb.get('allarmi/demo2')}")
    if atteso_vuoto:
        assert all(v == 0 for v in m.s.pos.values()) and p["quote"] == 0
    assert all(x[2]["side"] == "sell" for x in m.s.chiamate if x[0] == "POST"), "ha comprato"


def caso(nome, come=None, prepara=None, primi=("15:33:00", "15:43:00"), fine="expired", vuoto=True, **k):
    dice(nome); m = Mondo(**k); m.s.come = come or {}
    if prepara: prepara(m)
    for ora in primi:
        m.riassunto(m.giro("2027-01-04", ora), "lun")
    if prepara and hasattr(m, "dopo_lunedi"): m.dopo_lunedi()
    coda(m, fine=fine, atteso_vuoto=vuoto); return m


K = ("2027-01-04", "SPY")
def a(): caso("A. caso vero")
def b1(): caso("B1. vendita rifiutata da Alpaca (403) tutto il lunedi'", {K: "rifiuta"})
def b2(): caso("B2. accettata e poi 'rejected'", {K: "scartato"})
def b3(): caso("B3. risposta persa, ordine arrivato", {K: "perso"})
def b4(): caso("B4. mai arrivato", {K: "mai"})
def d1(): caso("D1. eseguita al 40% e chiusa", {K: ("parziale_chiuso", 0.4)})
def d2(): caso("D2. eseguita al 40%, aperta, scade la sera", {K: ("parziale_aperto", 0.4)})
def d3(): caso("D3. aperta, eseguita tutta dopo i 60 secondi", {K: "aperto"}, fine="filled")
def d4():
    dice("D4. 40% e incastrata per tre giorni, poi scade"); m = Mondo(); m.s.come = {K: ("parziale_aperto", 0.4)}
    m.riassunto(m.giro("2027-01-04"), "lun")
    for g in ("2027-01-05", "2027-01-06"): m.riassunto(m.giro(g), "incastrata")
    coda(m, DOPO[2:])


def prezzi_giu(*sim, vecchi=False):
    def f(m):
        vero = m.s.get
        def get(url, params=None, timeout=None, allow_redirects=True):
            for s in sim:
                if f"/stocks/{s}/trades/latest" in url:
                    if vecchi:
                        r = vero(url, params, timeout, allow_redirects); j = r.json(); j["trade"]["t"] = "2027-01-01T20:00:00Z"
                        r.json = lambda j=j: j; return r
                    raise TimeoutError(f"prezzo {s} giu'")
            return vero(url, params, timeout, allow_redirects)
        m.s.get = get
        m.dopo_lunedi = lambda: setattr(m.s, "get", vero)
    return f


def g1(): caso("G1. prezzo BOXX giu'", prepara=prezzi_giu("BOXX"))
def g2(): caso("G2. prezzo IEF giu'", prepara=prezzi_giu("IEF"))
def g3(): caso("G3. prezzi BOXX e IEF vecchi", prepara=prezzi_giu("BOXX", "IEF", vecchi=True))
def g4(): caso("G4. prezzo SPY giu' tutto il lunedi'", prepara=prezzi_giu("SPY"))
def g5(): caso("G5. prezzo SPY vecchio tutto il lunedi'", prepara=prezzi_giu("SPY", vecchi=True))
def g6():
    dice("G6. Yahoo giu' (SPY e IEF negli errori)"); vero = E.scarica_dati
    E.scarica_dati = V.E.scarica_dati = lambda: {"errori": {"SPY": "giu'", "IEF": "giu'"}}
    try:
        m = Mondo(); m.riassunto(m.giro("2027-01-04"), "lun"); coda(m)
    finally: E.scarica_dati = V.E.scarica_dati = vero
def g7():
    """A conto vuoto, prezzo SPY giu'."""
    dice("G7. conto gia' vuoto e prezzo SPY giu'"); m = Mondo(); m.giro("2027-01-04"); prezzi_giu("SPY")(m)
    for o in ("15:33:00", "15:43:00"): m.riassunto(m.giro("2027-01-05", o), "mar")
    m.dopo_lunedi(); coda(m, DOPO[1:])


def h(prepara=None, come=None, nome="H. installata martedi': lunedi' la versione di prima ha venduto lo SPY e comprato BOXX"):
    dice(nome)
    m = Mondo(parti={"20-vigilia": {"quote": 0.0, "contanti": 9.8, "fermi": 81.67}}, pos={"SPY": 0, "BOXX": "81.67"}, stato={"interessi_fino_al": "2027-01-04", "giri": {"2026-12-31": {}, "2027-01-04": {}}})
    m.s.come = come or {}
    if prepara: prepara(m)
    for ora in ("15:33:00", "15:43:00"): m.riassunto(m.giro("2027-01-05", ora), "mar")
    if prepara: m.dopo_lunedi()
    coda(m, DOPO[1:])
def h1(): h()
def h2(): h(prezzi_giu("BOXX"), nome="H2. come H, prezzo BOXX giu'")
def h3(): h(come={("2027-01-05", "BOXX"): ("parziale_chiuso", 0.4)}, nome="H3. come H, BOXX venduto al 40% e chiuso")
def h4(): h(come={("2027-01-05", "BOXX"): "rifiuta"}, nome="H4. come H, BOXX rifiutato")


def j():
    """Se sulla macchina le altre avessero ancora quote."""
    caso("J. anche 50, 56, 96 e 88 piene", parti={"50-VIX9D": {"quote": 27.0, "contanti": -9800.0}, "56-incertezza": {"quote": 27.0, "contanti": -9800.0}, "96-volatilità": {"quote": 27.0, "contanti": -9800.0},
                                                  "88-IEF-fine-mese": {"quote": 220.1953, "contanti": -9800.0}})
def f():
    dice("F. interruttore FERMO lunedi', tolto martedi'"); m = Mondo(); (m.c / "FERMO").write_text("x")
    m.riassunto(m.giro("2027-01-04"), "lun"); (m.c / "FERMO").unlink(); coda(m)
def c():
    dice("C. quote toccate a mano: conto 20 SPY, parti 27,1539"); m = Mondo(pos={"SPY": 20})
    m.riassunto(m.giro("2027-01-04"), "lun"); assert not [x for x in m.s.chiamate if x[0] == "POST"]


def p():
    """La prova a secco dell'installazione, con lo stato pieno e poi vuoto, a borsa chiusa."""
    import io, contextlib, os
    dice("P. prova dell'installazione")
    for vuoto in (False, True):
        m = Mondo()
        if vuoto: m.giro("2027-01-04")
        m.s.aperto = False; m.s.ora = "10:00:00"; n = len(m.s.chiamate); b = io.StringIO()
        os.environ["STATE_DIRECTORY"], os.environ["CREDENTIALS_DIRECTORY"] = str(m.c), str(m.dir / "cred")
        with contextlib.redirect_stdout(b): usc = V.principale(["--prova"], cliente=E.Alpaca(m.s), scrivi=lambda *a: 1 / 0)
        t = b.getvalue().splitlines(); assert not [x for x in m.s.chiamate[n:] if x[0] == "POST"]
        print("vuoto" if vuoto else "pieno", "uscita", usc, "|", t[-1]); print("   " + "\n   ".join(x for x in t if "ordine che manderebbe" in x or "parte " in x))


if __name__ == "__main__":
    tutti = {k: v for k, v in list(globals().items()) if k in "a b1 b2 b3 b4 d1 d2 d3 d4 g1 g2 g3 g4 g5 g6 g7 h1 h2 h3 h4 j f c p".split()}
    for k in sys.argv[1:] or tutti: tutti[k]()
