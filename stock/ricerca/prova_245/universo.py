"""Prova 245, passo 1: l'elenco dei fondi (solo nomi e borsa, nessun prezzo)."""
import warnings
import pandas as pd
import requests
from stock.ricerca.simboli import simboli_noti
from stock.ricerca.prova_245.comune import D

FONDO = r"\bETF\b|\bETFs\b|iShares|\bSPDR\b|ProShares|Direxion|PowerShares|Vanguard|WisdomTree|First Trust|VanEck|Market Vectors|Global X|Schwab .*(ETF|Fund)|Xtrackers|\bFund\b|Gold Trust|Silver Trust|Gold Shares|Silver Shares|Platinum|Palladium|\bIndex\b|\bPortfolio\b|Guggenheim|ALPS|Pacer|FlexShares|GraniteShares|Innovator|JPMorgan BetaBuilders|Franklin FTSE|SPDR"
NON_FONDO = r"Common Stock|Common Shares|Ordinary Share|American Depositary|Depositary (Shares|Receipt)|Preferred|Warrant|\bUnits?\b|\bRights?\b|Notes? due|\bETN\b|\bETNs\b|Exchange[- ]Traded Notes|Class [A-C] |Acquisition|Subordinat|Debenture"
LEVA = (r"(?<![\w.])-?\d(?:\.\d+)?[xX]\b|ProShares.*\b(?:Ultra|UltraPro|UltraShort)\b|ProShares.*\bShort(?![- ](?:Term|Duration|Income|Maturity))\b|Direxion Daily|"
        r"\bBull\b|\bBear\b|Inverse|Leveraged|MicroSectors|Daily Target|Daily Long|Daily Short|Short VIX")


def elenco():
    f = D / "attivita_alpaca.csv"
    if not f.exists():
        righe = []
        for st in ("active", "inactive"):
            r = requests.get("https://paper-api.alpaca.markets/v2/assets", params={"status": st, "asset_class": "us_equity"}, timeout=90); r.raise_for_status()
            righe += [{"simbolo": a["symbol"], "borsa": a["exchange"], "stato": st, "nome": a.get("name", ""), "facile": a.get("easy_to_borrow")} for a in r.json()]
        pd.DataFrame(righe).to_csv(f, index=False)
    return pd.read_csv(f, keep_default_na=False)


def main():
    warnings.filterwarnings("ignore", message="This pattern")
    a = elenco()
    a = a[a.borsa.isin(["ARCA", "BATS", "NASDAQ", "NYSE", "AMEX"]) & a.simbolo.str.fullmatch(r"[A-Z]{1,5}")]
    a = a.sort_values("stato").drop_duplicates("simbolo")            # se c'è l'attivo, vale quello
    noti = set(simboli_noti())
    fondo = a.nome.str.contains(FONDO, case=False) & ~a.nome.str.contains(NON_FONDO, case=False)
    f = a[fondo].copy()
    f["leva_o_inverso"] = f.nome.str.contains(LEVA, case=False)
    f["in_simboli_noti"] = f.simbolo.isin(noti)
    f.sort_values("simbolo").to_csv(D.parent.parent / "prova_245" / "fondi.csv", index=False)
    print("attività", len(a), "fondi", len(f), "con leva o inversi", int(f.leva_o_inverso.sum()), "chiusi", int((f.stato == "inactive").sum()))
    print("fondi non in simboli_noti", int((~f.in_simboli_noti).sum()), "; simboli noti senza nome", len(noti - set(a.simbolo)))


if __name__ == "__main__":
    main()
