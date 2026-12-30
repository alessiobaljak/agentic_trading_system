"""Prova 220: regole di testo (solo testo, nessun prezzo): prezzo fissato sì/no, riacquisto di azioni sì/no, data del comunicato.
Uso: python3 -m stock.ricerca.prova_220.classifica           -> dati/p220/classificati.csv
     python3 -m stock.ricerca.prova_220.classifica campione N SEME FILE  -> scrive N depositi a caso da controllare a mano"""
import gzip, random, re, sys
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parent.parent / "dati" / "p220"; DOC = D / "testi"
NOTE = r"(?:convertible|exchangeable)[\w\s,%\-()']{0,80}?(?:notes|debentures|bonds)"
PREZZO = re.compile(rf"(?is)\b(?:pricing\s+of\b.{{0,300}}?{NOTE}|(?:prices|priced)\b.{{0,300}}?{NOTE}|{NOTE}.{{0,200}}?\b(?:were|have\s+been|has\s+been|was)\s+priced|announc\w+\s+the\s+pricing\b.{{0,300}}?{NOTE}|{NOTE}\s+(?:offering\s+)?pricing\b)")
PROSSIMO = re.compile(r"(?i)((concurrent(ly)?|contemporaneous(ly)?|simultaneous(ly)?)\s+with( the)?|with the|at the|upon|after( the)?|will|to|expects? to|intends? to|expected to|following the|upon the|until the|at the time of( the)?|determined at( the)?( time of)?|before( the)?|prior to( the)?|in connection with the)\s+(be\s+)?$")
TERMINI = re.compile(r"(?is)(conversion\s+(rate|price)\s+[^.]{0,80}?(\d|equal)|(bear(s|ing)?|accrue)\s+(cash\s+)?interest\s+[^.]{0,60}?\d(\.\d+)?\s*%|\d(\.\d+)?\s*%\s+(cash\s+)?(convertible|exchangeable)|zero[\s-]coupon|will not bear (regular )?(cash )?interest|initially\s+be\s+convertible|initial conversion (rate|price))")
RIAPERTURA = re.compile(r"(?is)(\breopening\b|further issuance of|(form|constitute)s? (a )?(single|same) (series|class|tranche)[^.]{0,80}?(with|as)|fungible with|additional[^.]{0,60}?notes[^.]{0,200}?(previously|originally) issued)")
SCAMBIO = re.compile(r"(?is)(will not receive any (cash )?proceeds|pricing of[^.]{0,60}exchange (offer|transaction)|announces[^.]{0,80}(privately negotiated )?exchange (agreements|transactions))")
FONDO = re.compile(r"(?i)(business development company|closed[\s-]end(ed)? (management )?(investment|fund))")
# modulo senza la parola «prezzo fissato» (chiusura o contratto di collocamento): il modulo contiene comunque il prezzo
CHIUSURA = re.compile(rf"(?is)\b(completed|closed|issued|sold|sale of|issuance of|consummated|issue and sell|agreed to sell|agreed to issue|to sell)\b.{{0,300}}?{NOTE}")
CONTRATTO = re.compile(r"(?i)(purchase agreement|underwriting agreement)")
MESI = r"(?:Jan(?:uary|\.)?|Feb(?:ruary|\.)?|Mar(?:ch|\.)?|Apr(?:il|\.)?|May|June?\.?|July?\.?|Aug(?:ust|\.)?|Sep(?:t(?:ember|\.)?|\.|tember)?|Oct(?:ober|\.)?|Nov(?:ember|\.)?|Dec(?:ember|\.)?)"
DATA = re.compile(rf"(?i)\b{MESI}\s*\d{{1,2}}\s*,\s*20\d\d")
RICOMPRA = re.compile(r"(?i)(re-?purchas\w*|buy[\s-]?back|buy back|\bpurchas(e|es|ing)\b)")
AZIONI = re.compile(r"(?i)(common stock|common shares|ordinary shares|\bADSs?\b|american depositary shares|shares of (its|the company|class [abc])|its (own )?shares|share re-?purchase|stock re-?purchase|share buy-?back|class [abc] shares)")


def frasi(t):
    t = re.sub(r"\s+", " ", t)
    return re.split(r"(?<=[a-z0-9\")%”]\.)\s+(?=[A-Z(\"“])", t)


def prezzo_in(t):
    """Primo punto del testo in cui il prezzo è detto come fissato (non «sarà fissato»)."""
    for m in PREZZO.finditer(t):
        if not PROSSIMO.search(re.sub(r"\s+", " ", t[max(0, m.start() - 60):m.start()])): return m
    return None


def data_contratto(t):
    """Data del contratto di collocamento (è il giorno del prezzo): «On <data> ... entered into a purchase agreement» o «purchase agreement, dated (as of) <data>»."""
    t = re.sub(r"\s+", " ", t)
    for p in (rf"(?i)(?:purchase|underwriting) agreement[^;]{{0,60}}?\bdated,?( as of)? (?P<d>{MESI} ?\d{{1,2}} ?, ?20\d\d)",
              rf"(?i)\bOn (?P<d>{MESI} ?\d{{1,2}} ?, ?20\d\d)[^;]{{0,250}}?\bentered into (a|an|the) (purchase|underwriting) agreement",
              rf"(?i)\bOn (?P<d>{MESI} ?\d{{1,2}} ?, ?20\d\d)[^;]{{0,200}}?\bagreed to (sell|issue)\b"):
        m = re.search(p, t)
        if m:
            g = pd.to_datetime(re.sub(r"(?i)\bsept\b\.?", "Sep", m.group("d")).replace(".", " "), errors="coerce", format="mixed")
            if pd.notna(g): return str(g.date())
    return ""


def ricompra(t):
    for f in frasi(t):
        if len(f) > 1500 or not RICOMPRA.search(f) or not AZIONI.search(f): continue
        # chi compra è un detentore o una controparte (per coprirsi), non la società
        if re.search(r"(?i)\bholders?\b.{0,200}\bmay\b.{0,60}\b(purchase|sell|buy|enter)", f): continue
        for m in RICOMPRA.finditer(f):
            prima, dopo, v = f[max(0, m.start() - 120):m.start()], f[m.end():m.end() + 160], m.group(0).lower()
            intorno = prima + m.group(0) + dopo
            if not AZIONI.search(intorno): continue
            if re.search(r"(?i)(holders?\b.{0,60}require|require (the company|us|\w+) to|fundamental change|capped call|call spread|note hedge|convertible note hedge|hedge (transaction|counterpart)|option counterpart|initial purchasers?|underwriters?|purchasers of the notes|derivative|warrant|over-?allot|option to (re)?purchase|right to (re)?purchase|redemption)", prima[-120:] + m.group(0)): continue
            if v.startswith("purchas"):
                # «purchase» conta solo se è la società che compra le proprie azioni
                if not re.search(r"(?i)^\s*.{0,60}?(shares of (its|the company's|our)( outstanding)?( class [abc])? (common|ordinary)|of its (own )?(common stock|ordinary shares|shares|ADSs))", dopo): continue
                if not re.search(r"(?i)(use|proceeds|company (will|intends|expects|plans)|we (will|intend|expect|plan)|concurrent\w*)", f): continue
            else:
                if re.match(r"(?i)^\s*(of )?(the |any |its |our |a portion of )?(outstanding |existing |remaining )?[\d.%\s]*(convertible |exchangeable |senior )+(subordinated )?(notes|debentures)", dopo): continue
                if re.search(r"(?i)(notes|debentures)( to be)?\s*$", prima): continue
                # l'oggetto del riacquisto devono essere le azioni: «share repurchases», «repurchase ... common stock» senza obbligazioni in mezzo
                avanti = re.split(r"(?i)\b(notes|debentures)\b", dopo)[0]
                if not (AZIONI.search(m.group(0) + avanti) or re.search(r"(?i)(share|stock)[\s-]*$", prima) or re.search(r"(?i)(common stock|common shares|ordinary shares|\bADSs?\b)[^.]{0,60}(to be |being |that (are|will be) )$", prima)): continue
            return intorno.strip()
    return ""


def leggi(acc, righe):
    out = []
    for x in righe.itertuples():
        f = DOC / f"{acc}__{x.file}.txt.gz"
        if f.exists() and (x.tipo.startswith("EX-99") or x.tipo.startswith("8-K")): out.append((x.tipo, gzip.open(f, "rt", encoding="utf-8").read()))
    return sorted(out, key=lambda z: (not z[0].startswith("EX-99"), z[0]))


def classifica(acc, righe):
    T = leggi(acc, righe); r = dict(acc=acc, esito="", riacquisto=0, data_comunicato="", frase="", frase_ricompra="", come="")
    if not T: r["esito"] = "senza testo utile"; return r
    scelto = None
    for tipo, t in T:
        # nel comunicato il prezzo deve stare nel titolo o nell'attacco (non in un conto trimestrale che lo ricorda); nel modulo ovunque
        m = prezzo_in(t[:2500] if tipo.startswith("EX-99") else t[:20000])
        if m: scelto = (tipo, t, m); break
    contratto = ""
    if not scelto:
        for tipo, t in T:
            if not tipo.startswith("8-K"): continue
            m = CHIUSURA.search(t[:25000]); d0 = data_contratto(t[:25000])
            if m and d0 and CONTRATTO.search(t[:25000]): scelto, contratto = (tipo, t, m), d0; break
    if not scelto: r["esito"] = "nessun prezzo fissato"; return r
    r["come"] = "chiusura o contratto" if contratto else "annuncio del prezzo"
    tipo, t, m = scelto; lead = t[:6000] if tipo.startswith("EX-99") else t[max(0, m.start() - 1500):m.end() + 3000]
    r["frase"] = re.sub(r"\s+", " ", t[max(0, m.start() - 100):m.end() + 120])
    tutto = "\n".join(x[1] for x in T)
    if not TERMINI.search(tutto): r["esito"] = "senza tasso o conversione"
    elif RIAPERTURA.search(lead): r["esito"] = "riapertura"
    elif SCAMBIO.search(lead): r["esito"] = "scambio senza soldi nuovi"
    elif FONDO.search(tutto[:30000]): r["esito"] = "fondo chiuso"
    else: r["esito"] = "valido"
    dati = DATA.findall(t[:2500]) if tipo.startswith("EX-99") else []
    if tipo.startswith("EX-99"): d = DATA.search(t[:2500])
    else:
        prima = list(DATA.finditer(t[max(0, m.start() - 600):m.end() + 100])); d = next((x for x in reversed(prima) if x.start() < 600), prima[0] if prima else None)
    if d:
        g = pd.to_datetime(re.sub(r"(?i)\bsept\b\.?", "Sep", d.group(0)).replace(".", " "), errors="coerce", format="mixed")
        if pd.notna(g): r["data_comunicato"] = str(g.date())
    if contratto: r["data_comunicato"] = contratto
    pertinenti = [t] if contratto else []
    pertinenti += [x for k, x in T if prezzo_in(x[:2500] if k.startswith("EX-99") else x[:20000])]
    if not contratto and not tipo.startswith("8-K"): pertinenti += [x for k, x in T if k.startswith("8-K")]
    fr = next((s for s in map(ricompra, pertinenti) if s), "")
    r["riacquisto"], r["frase_ricompra"] = int(bool(fr)), fr
    return r


def tutti():
    d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False); R = []
    for acc, g in d.groupby("acc", sort=True):
        x = g.iloc[0]; R.append(dict(classifica(acc, g), ciks=x.ciks, deposito=x.data, periodo=x.periodo, nome=x.nome, forma=x.forma))
    c = pd.DataFrame(R)
    # data del comunicato fuori posto (dopo il deposito o più di 60 giorni prima): vale il periodo del modulo
    g, dep = pd.to_datetime(c.data_comunicato, errors="coerce"), pd.to_datetime(c.deposito)
    # nei moduli di chiusura la data è quella del contratto: se è vecchia l'evento cade poi per la regola delle 5 sedute
    no = g.isna() | (g > dep) | ((g < dep - pd.Timedelta(days=60)) & (c.come != "chiusura o contratto")); c.loc[no, "data_comunicato"] = c.periodo[no].where(c.periodo[no] != "", c.deposito[no])
    c.to_csv(D / "classificati.csv", index=False); return c


def campione(n, seme, file):
    c = pd.read_csv(D / "classificati.csv", dtype={"ciks": str}, keep_default_na=False); d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False)
    scelti = random.Random(int(seme)).sample(sorted(c.acc), int(n)); c = c.set_index("acc")
    with open(file, "w") as f:
        for k, a in enumerate(scelti):
            x = c.loc[a]; T = leggi(a, d[d.acc == a])
            f.write(f"#{k} {a} {x['nome'][:50]} | ESITO={x.esito} RIACQ={x.riacquisto} comun={x.data_comunicato} dep={x.deposito}\n")
            for tipo, t in T[:2]:
                t = re.sub(r"\s+", " ", t); i = 0
                if tipo.startswith("8-K"):
                    m = re.search(r"(?i)item\s*(1\.01|2\.03|3\.02|7\.01|8\.01|2\.02|5\.02|9\.01)", t); i = m.start() if m else 0
                f.write(f"  [{tipo}] {t[i:i + (520 if tipo.startswith('EX') else 380)]}\n")
                if x.esito != "valido" and tipo.startswith("8-K"): break
            f.write(f"  PREZZO ({x.come}): {x.frase[:300]}\n")
            if x.frase_ricompra: f.write(f"  RICOMPRA: {x.frase_ricompra[:260]}\n")
            tutto = re.sub(r"\s+", " ", " ".join(t for _, t in T))
            if not x.frase_ricompra and x.esito == "valido":
                s = [tutto[max(0, m.start() - 80):m.end() + 100] for m in re.finditer(r"(?i)(re-?purchas\w+|buy-?back)(?=.{0,80}(common stock|shares|ADS))", tutto) if not re.search(r"(?i)(fundamental change|require)", tutto[max(0, m.start() - 100):m.end() + 60])]
                for y in s[:2]: f.write(f"  [non contata] {y}\n")
    print("scritti", len(scelti), file)


if __name__ == "__main__":
    if len(sys.argv) > 1: campione(*sys.argv[2:])
    else:
        c = tutti(); print(c.esito.value_counts().to_dict()); v = c[c.esito == "valido"]; print("validi", len(v), "con riacquisto", int(v.riacquisto.sum())); print(v.deposito.str[:4].value_counts().sort_index().to_dict())
