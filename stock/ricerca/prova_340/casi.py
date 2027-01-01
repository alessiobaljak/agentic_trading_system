"""Prova 340, passo 2: dai testi agli annunci (importo nel paragrafo), i casi, i filtri di prezzo e di scambi. Nessun rendimento.
Letture in AMBIGUITA.md. Scrive dati/p340/casi.csv (tutti i depositi con il motivo) e stampa i conteggi.
    python3 -m stock.ricerca.prova_340.casi            # casi
    python3 -m stock.ricerca.prova_340.casi campione   # i 40 casi a caso (seme 340) in dati/p340/campione.txt"""
import gzip, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_340.scarica import DATI, TESTI, trovati

RIC = DATI.parent
PROVA_BORSA = re.compile(r"^(CBX|IGZ|ZBZX)(~|$)")
MESI = "january|february|march|april|may|june|july|august|september|october|november|december"
DATA = re.compile(rf"\b({MESI})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})")
DATA_INV = re.compile(rf"\b(\d{{1,2}})\s+({MESI})\s+(\d{{4}})")
IMP = r"(?:(?:us|(?<![a-z]))\$\s?(?P<d>\d{1,3}(?:,\d{3})*(?:\.\d+)?|\.\d+)(?!\s?(?:million|billion|\d))|(?<![\d$.])(?P<c>\d+(?:\.\d+)?)\s?(?:cents|¢))"
PER = r"(?:\s*\([^)$]{0,40}\))?\s*(?:per|a|on each|for each)\s+(?:(?:outstanding|issued)\s+)?(?:(?:common|ordinary|class [a-z]|american depositary)\s+)?(?:share|unit|ads)\b"
SPEC = r"special(?:[ \-,]+(?!dividend)[a-z\-]+){0,3}?[ \-,]+dividend"
G = r"(?:[^$.;]|\.(?!\s))"
DOPO = re.compile(SPEC + r"s?\b" + G + r"{0,220}?(?:\$\s?[\d,.]+\s?(?:million|billion)" + G + r"{0,50}?)?" + IMP + PER)
SENZA = re.compile(SPEC + r"s?\b(?:\s*\([^)$]{0,40}\))?\s+(?:of|in the amount of|equal to)\s+(?:approximately )?(?:us)?\$\s?(?P<d>\d{0,2}\.\d+)(?!\s?(?:million|billion|\d))(?P<c>)")
PERSH = re.compile(SPEC + r"s? (?:per|a) share of (?:us)?\$\s?(?P<d>\d{0,3}\.\d+)(?!\s?(?:million|billion|\d))(?P<c>)")
SUBITO = re.compile(r"(?:us|(?<![a-z]))\$(?P<d>\d{0,3}\.\d{2})(?P<c>) (?:one-time )?" + SPEC)
NOMINALE = re.compile(r",? ?(?:with )?(?:a )?(?:par|nominal) value (?:of )?(?:us)?\$\s?\d*\.\d+(?: per share)?|(?:us)?\$\s?\d*\.\d+(?: per share)? (?:par|nominal) value(?: per share)?")
PRIMA = re.compile(IMP + PER + r"(?:(?!\band\b|quarterly|regular|monthly)" + G + r"){0,50}?" + SPEC)
VERBO = re.compile(r"declar|announc|approv|authoriz|will pay|to pay|intends to|plans to")
PRIVILEGIATE = re.compile(r"preferred (?:stock|share|unit)|depositary share representing")
ORDINARIA = re.compile(r"(?:quarterly|regular)(?: cash)? dividend(?: of)?\s*(?:approximately )?(?:us)?$")
VECCHIA = re.compile(r"(?:was|were) paid\b|paid a (?:one-time )?special|(?:includ|exclud)\w+ (?:a |the )?(?:\$[\d.]+ (?:million|billion) )?(?:one-time )?special|payment of [^.]{0,80}made in")
IN_AZIONI = re.compile(r"special stock dividend|payable (?:solely |entirely )?in (?:additional )?shares|in the form of (?:additional )?(?:shares|stock)")


def annuncio(testo, giorno):
    """(importo, frammento) del primo annuncio nel deposito, o (None, motivo). testo: minuscole, spazi singoli."""
    motivo = "senza_importo"
    testo = NOMINALE.sub("", testo)
    for schema in (DOPO, PRIMA, PERSH, SENZA, SUBITO):
        for m in schema.finditer(testo):
            v = float(m["d"].replace(",", "")) if m["d"] else float(m["c"]) / 100
            fin = testo[max(0, m.start() - 350):m.end() + 350]
            vicino = testo[max(0, m.start() - 60):m.end() + 80]
            if not v > 0:
                continue
            if schema is DOPO and ORDINARIA.search(testo[max(m.start(), m.start("d" if m["d"] else "c") - 60):m.start("d" if m["d"] else "c")].rstrip("$ ")):
                continue
            if PRIVILEGIATE.search(vicino):
                motivo = "privilegiate"
                continue
            if IN_AZIONI.search(vicino):
                motivo = "in_azioni"
                continue
            date = []
            for mm, g, a in DATA.findall(fin):
                try:
                    date.append(pd.Timestamp(f"{mm} {g} {a}"))
                except ValueError:
                    pass
            for g, mm, a in DATA_INV.findall(fin):
                try:
                    date.append(pd.Timestamp(f"{mm} {g} {a}"))
                except ValueError:
                    pass
            if not VERBO.search(fin):
                motivo = "senza_verbo"
                continue
            if date and max(date) < giorno - pd.Timedelta(days=3):
                motivo = "passata"
                continue
            if VECCHIA.search(vicino) and not (date and max(date) > giorno):
                motivo = "passata"
                continue
            anni = [int(a) for a in re.findall(r"\b(?:in|during|fiscal|quarter of) (20[0-2]\d)\b", vicino)]
            if not date and anni and max(anni) < giorno.year:
                motivo = "passata"
                continue
            return v, testo[max(0, m.start() - 300):m.end() + 300]
    return None, motivo


def depositi():
    R = []
    for r in trovati().itertuples():
        x = json.loads(gzip.decompress((TESTI / f"{r.adsh}.json.gz").read_bytes()))
        giorno = pd.Timestamp(r.data)
        testo = " ‖ ".join(t for _, t in x["documenti"]).lower()
        testo = re.sub(r"\s+", " ", testo.translate(str.maketrans("’‘“”–—", "''\"\"--")))
        v, f = annuncio(testo, giorno)
        R.append(dict(adsh=r.adsh, cik=r.cik, nome=r.nome, data=giorno, accettato=pd.to_datetime(x["accettato"], format="%Y%m%d%H%M%S", errors="coerce"),
                      importo=v, frammento=f if v else "", motivo="" if v else f, fusione=x["fusione"], scorporo=x["scorporo"]))
    return pd.DataFrame(R)


def prezzi():
    p = pd.read_parquet(RIC / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    p = p[(p.dollari > 0) & (p.c_r > 0) & ~p.col.str.match(PROVA_BORSA)]
    p = p[~((p.simbolo == "IBO") & (p.data < "2019-01-01"))]
    vault.controlla_serie(pd.DatetimeIndex(p.data))
    return p


def calendario():
    s = pd.read_csv(RIC / "SPY.csv", parse_dates=["Date"])
    s = s[(s.Date >= "2015-06-01") & (s.Date <= vault.FINE_SVILUPPO)]
    return pd.DatetimeIndex(s.Date)


def tavole(p, cal):
    """Prezzo grezzo e mediana degli scambi delle 20 sedute (almeno 15 con scambi), per seduta e serie."""
    p = p[p.data.isin(cal)]
    R = p.pivot(index="data", columns="col", values="c_r").reindex(cal).astype("float32")
    D = p.pivot(index="data", columns="col", values="dollari").reindex(cal).astype("float32")
    return R, D.rolling(20, min_periods=15).median()


def casi():
    d = depositi()
    cal = calendario()
    a = d.accettato.fillna(d.data + pd.Timedelta(hours=17))
    i = cal.searchsorted(a.dt.normalize())
    tardi = (i < len(cal)) & (cal[np.minimum(i, len(cal) - 1)] == a.dt.normalize()) & (a.dt.hour >= 16)
    i = i + np.asarray(tardi)
    d["it"] = np.where(i < len(cal), i, -1)
    d["t"] = pd.NaT
    d.loc[d.it >= 0, "t"] = cal[d.it[d.it >= 0]]
    # lo stesso caso: stessa società e stesso importo entro 120 giorni dal primo annuncio
    d = d.sort_values(["accettato", "adsh"]).reset_index(drop=True)
    ultimo = {}
    for k, r in d[d.motivo == ""].iterrows():
        ch = (r.cik, round(r.importo, 4))
        if ch in ultimo and (r.data - ultimo[ch]).days <= 120:
            d.at[k, "motivo"] = "gia_annunciata"
        else:
            ultimo[ch] = r.data
    d.loc[(d.motivo == "") & d.fusione, "motivo"] = "fusione"
    d.loc[(d.motivo == "") & d.scorporo, "motivo"] = "scorporo"
    d.loc[(d.motivo == "") & d.nome.str.contains(r"\b(?:Fund|ETF)\b", case=False, regex=True), "motivo"] = "fondo"
    d.loc[(d.motivo == "") & (d.it < 1), "motivo"] = "fuori_calendario"
    # la serie di prezzi della società, dal legame (mai dal simbolo dei moduli)
    p = prezzi()
    R, MED = tavole(p, cal)
    L = pd.read_parquet(RIC / "legame_tutte.parquet")
    L = L[L.cik.isin(d.cik)]
    d["col"], d["prezzo"], d["mediana"] = "", np.nan, np.nan
    for k, r in d[d.motivo == ""].iterrows():
        g = cal[r.it - 1]
        x = L[(L.cik == r.cik) & (L.da <= g + pd.Timedelta(days=5)) & (L.a >= g)]
        cand = [(MED.at[g, c] if np.isfinite(MED.at[g, c]) else 0.0, c) for c in x.col if c in R.columns and np.isfinite(R.at[g, c])]
        if not cand:
            d.at[k, "motivo"] = "senza_serie" if not len(x) else "senza_barra_prima"
            continue
        med, c = max(cand)
        d.at[k, "col"], d.at[k, "prezzo"], d.at[k, "mediana"] = c, float(R.at[g, c]), float(med)
    d["resa"] = d.importo / d.prezzo
    ok = d.motivo == ""
    d.loc[ok & ((d.resa < 0.01) | (d.resa > 0.40)), "motivo"] = "resa_fuori_da_1_40"
    d.loc[(d.motivo == "") & (d.prezzo < 5), "motivo"] = "prezzo_sotto_5"
    d.loc[(d.motivo == "") & ~(d.mediana >= 2e6), "motivo"] = "scambi_sotto_2_milioni"
    return d


def main():
    if "campione" in sys.argv:
        d = pd.read_csv(DATI / "casi.csv")
        s = d[d.motivo.isna()].sample(40, random_state=340).sort_values("data")
        (DATI / "campione.txt").write_text("".join(f"{k:02d} {r.nome[:45]} | {r.data[:10]} | {r.importo} $ | prezzo {r.prezzo:.2f}\n    {r.frammento}\n"
                                                   for k, r in enumerate(s.itertuples(), 1)))
        s[["adsh", "cik", "nome", "data", "importo", "prezzo"]].to_csv(Path(__file__).with_name("campione40.csv"), index=False)
        return
    d = casi()
    d.to_csv(DATI / "casi.csv", index=False)
    d[d.motivo == ""][["adsh", "cik", "nome", "col", "data", "accettato", "t", "importo", "prezzo", "mediana", "resa"]].to_csv(Path(__file__).with_name("casi.csv"), index=False)
    print(d.motivo.replace("", "TENUTI").value_counts().to_string())
    print("tenuti per anno", d[d.motivo == ""].t.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
