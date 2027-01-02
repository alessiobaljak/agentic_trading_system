"""Scarica le quote giornaliere dei fondi e i flussi della banca centrale norvegese (prova 87), fermandosi a `anni_di_ricerca.FINE` nella stessa riga in cui legge.

    from forex.ricerca.prova_087 import flussi
    flussi.fondo("EWJ")        # tabella giorno -> nav, quote       (scarica se manca, poi legge la copia in dati/p087/flussi_ANNO/)
    flussi.norvegia()          # tabella settimana (domenica) -> una colonna per foglio e tipo di cliente
    python3 -m forex.ricerca.prova_087.flussi        # scarica tutto quello che manca, una richiesta ogni 2 secondi

La cartella porta l'anno di FINE: chi giudica ha un'altra cartella, vuota, e i file si scaricano da capo fino al suo ultimo giorno.
I file scaricati non vanno mai nel repository (licenza d'uso personale)."""
from __future__ import annotations
import io, json, time, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar

CARTELLA = ar.DATI / "p087" / f"flussi_{ar.FINE.year}"
ULTIMO = int(ar.FINE.strftime("%Y%m%d"))
CHI = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
US = "https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&userType=individual&component=fundDownload&portfolioId="
UK = "https://www.blackrock.com/varnish-api/uk-retail01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=ishares-uk&locale=en_GB&userType=individual&component=fundDownload&portfolioId="
PRO = "https://accounts.profunds.com/etfdata/ByFund/{}-historical_nav.csv"
SSUS = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{}.xlsx"
SSEU = "https://www.ssga.com/uk/en_gb/institutional/library-content/products/fund-data/etfs/emea/navhist-emea-en-{}.xlsx"
NORGES = "https://www.norges-bank.no/globalassets/marketdata/moa/valutahandel/publtab.xlsx"

_u = """EWA 239607 EWC 239615 EWD 239684 EWG 239650 EWH 239657 EWI 239664 EWJ 239665 EWK 239610 EWL 239685 EWN 239671 EWO 239609 EWP 239683 EWQ 239648 EWS 239678 EWU 239690
EWW 239670 EZA 239680 EZU 239644 ENOR 239673 ENZL 239672 EPOL 239676 TUR 239689 EDEN 239621 EFNL 239647 SCJ 239666 EWUS 239691 EUFN 239645 EFA 239623 IEFA 244049 EEM 239637
IEMG 244050 ACWX 239594 SCZ 239627 IEV 239736 IEUR 264617 EPP 239674 IGOV 239830 ISHG 239829 EMB 239572 HEWJ 259624 HEZU 268708 HEFA 259622 HEEM 268704 HAWX 273768 HSCZ 273771
MCHI 239619 FXI 239536 EWY 239681 TLT 239454 SHY 239452 IVV 239726 IWM 239710 HYG 239565 LQD 239566 AGG 239458 IEF 239456 TIP 239467 EWZ 239612 EWT 239686 INDA 239659 EWM 239669 THD 239688
EIDO 239661 LEMB 239528 IAU 239561 SLV 239855 GSG 239757 ACWI 239600 ILF 239761
EIRL 239662 IEUS 239537 IDEV 286762 IXUS 244048 EFV 239628 EFG 239622 EFAV 239626 IDV 239499 URTH 239696 IPAC 264619""".split()
ISHARES = dict(zip(_u[::2], _u[1::2]))
EUROPEI = {f"uk_{p}": p for p in ("251900 253743 251903 251904 251882 251891 251892 "
           "251851 251860 251861 251863 251866 251867 251868 251869 251871 251857 251858 251874 251875 251877 251878 251879 251881 251929 253712 253716 253717 253721 253729 253732 253733 253734 253735 253739 253740 253742 253744 253745 "
           "251714 251715 251716 251750 253713 253741 251920 251873 251832 251833 251803 251798").split()}
PROSHARES = "EUO ULE EUFX YCS YCL CROC EPV UPV EWV EZJ EFU EFZ EFO EUM EEV EET FXP XPP YXI".split()
STATE = {**{n: SSUS.format(n.lower()) for n in "FEZ SPDW SPEM CWI BWX GXC GLD".split()}, **{n: SSEU.format(n) for n in ("sppe-gy", "spy5-gy")}}


def _prendi(indirizzo: str, prove: int = 4) -> bytes:
    for k in range(prove):
        try:
            x = urllib.request.urlopen(urllib.request.Request(indirizzo, headers=CHI), timeout=120).read(); time.sleep(2); return x
        except Exception:
            time.sleep(2 if k == prove - 1 else 15 * (k + 1))
            if k == prove - 1: raise


def _ishares(indirizzo: str) -> pd.DataFrame:
    h = json.loads(_prendi(indirizzo))["componentsByNameMap"]["fundDownload"]["containersByNameMap"]["historical"]["dataPointsByNameMap"]
    r = [(a, b, c) for a, b, c in zip(h["asof"]["value"], h["nav"]["value"], h["sharesOutstanding"]["value"]) if a <= ULTIMO]      # il taglio, nella riga che legge
    return pd.DataFrame(r, columns=["giorno", "nav", "quote"])


def _proshares(sigla: str) -> pd.DataFrame:
    d = ar.taglia(pd.read_csv(io.BytesIO(_prendi(PRO.format(sigla)))), "Date")
    q = next(c for c in d.columns if c.startswith("Shares Outstanding")); v = next(c for c in d.columns if c.strip() == "NAV")
    return pd.DataFrame({"giorno": pd.to_datetime(d["Date"]).dt.strftime("%Y%m%d").astype(int), "nav": pd.to_numeric(d[v], errors="coerce"), "quote": 1000 * pd.to_numeric(d[q], errors="coerce")})


def _state(indirizzo: str) -> pd.DataFrame:
    t = pd.read_excel(io.BytesIO(_prendi(indirizzo)), header=None, dtype=object); r = next(i for i in range(12) if str(t.iloc[i, 0]).strip() == "Date"); n = [str(x).strip() for x in t.iloc[r]]
    t = t.iloc[r + 1:]; t.columns = n; t["Date"] = pd.to_datetime(t["Date"], errors="coerce", dayfirst=False, format="mixed"); t = ar.taglia(t[t["Date"].notna()], "Date")
    q = next(c for c in n if "Shares" in c)
    return pd.DataFrame({"giorno": t["Date"].dt.strftime("%Y%m%d").astype(int), "nav": pd.to_numeric(t["NAV"], errors="coerce"), "quote": pd.to_numeric(t[q], errors="coerce")})


def _scarica(nome: str) -> pd.DataFrame:
    if nome in ISHARES: return _ishares(US + ISHARES[nome])
    if nome in EUROPEI: return _ishares(UK + EUROPEI[nome])
    if nome in PROSHARES: return _proshares(nome)
    return _state(STATE[nome])


TUTTI = [*ISHARES, *EUROPEI, *PROSHARES, *STATE]


def fondo(nome: str) -> pd.DataFrame:
    f = CARTELLA / f"{nome}.csv.gz"
    if not f.exists():
        CARTELLA.mkdir(parents=True, exist_ok=True); d = _scarica(nome).dropna(subset=["giorno"]).drop_duplicates("giorno").sort_values("giorno"); d.to_csv(f, index=False)
    d = pd.read_csv(f); d.index = pd.to_datetime(d.pop("giorno").astype(int).astype(str)); d = ar.taglia(d.astype(float))
    d.loc[~(d.quote > 0), "quote"] = np.nan; d.loc[~(d.nav > 0), "nav"] = np.nan; return d.sort_index()


def norvegia() -> pd.DataFrame:
    """Acquisti netti di valuta estera, milioni di corone. Indice: la domenica in cui finisce la settimana."""
    f = CARTELLA / "norvegia.csv.gz"
    if not f.exists():
        CARTELLA.mkdir(parents=True, exist_ok=True); _norvegia_scarica().to_csv(f)
    return ar.taglia(pd.read_csv(f, index_col=0, parse_dates=True))


def _norvegia_scarica() -> pd.DataFrame:
    x = _prendi(NORGES); out = {}
    for k in ("Tab1", "Tab2", "Tab3"):      # insieme, a pronti, a termine
        t = pd.read_excel(io.BytesIO(x), sheet_name=k, header=None, dtype=object); dom = _domeniche(t)
        t = t.loc[:, [1] + [c for c in t.columns if c in dom and dom[c] <= ar.FINE]]      # il taglio, prima di ogni altra cosa
        blocco = 0
        for i in range(8, len(t)):
            nome = " ".join(str(t.iloc[i, 0]).split())
            if nome.startswith("Valutakj"): break                                        # solo la prima parte: acquisti netti
            chi = next((v for c, v in CLIENTI.items() if nome.startswith(c)), None)
            if chi: out.setdefault(f"{k}_{chi}", pd.Series(pd.to_numeric(t.iloc[i, 1:], errors="coerce").to_numpy(float), index=[dom[c] for c in t.columns[1:]]))
    return pd.DataFrame(out).sort_index()


CLIENTI = {"Rapport": "banche_che_riportano", "Utenlandske banker": "banche_estere", "Finansielle": "finanziari", "Ikke-finansielle": "non_finanziari", "Norske kunder": "norvegesi",
           "Utenlandske kunder": "esteri", "Norges Bank": "banca_centrale", "Oljeselskaper": "petrolifere"}


def _domeniche(t: pd.DataFrame) -> dict:
    """Colonna -> domenica della settimana, da anno (riga 5 del foglio) e numero di settimana (riga 6)."""
    d, anno = {}, None
    for c in t.columns[2:]:
        a = pd.to_numeric(t.iloc[4, c], errors="coerce"); s = "".join(ch for ch in str(t.iloc[5, c]).split(".")[0] if ch.isdigit())
        anno = int(a) if a == a and a else anno
        if anno and s: d[c] = pd.Timestamp.fromisocalendar(anno, int(s), 7)
    return d


if __name__ == "__main__":
    for n in TUTTI:
        try: d = fondo(n); print(n, d.index[0].date(), d.index[-1].date(), len(d), int(d.quote.isna().sum()), flush=True)
        except Exception as e: print(n, "ERRORE", type(e).__name__, str(e)[:150], flush=True)
    try: d = norvegia(); print("norvegia", d.shape, d.index[0].date(), d.index[-1].date(), flush=True)
    except Exception as e: print("norvegia ERRORE", type(e).__name__, str(e)[:150], flush=True)
