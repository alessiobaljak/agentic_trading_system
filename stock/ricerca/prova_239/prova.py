"""Prova 239: il doppio 7 di Connors. Uso: python3 -m stock.ricerca.prova_239.prova [conta]"""
import sys
from pathlib import Path

from stock.ricerca.prova_238 import motore as M


def segnale(close):
    mn, mx = close.rolling(7).min(), close.rolling(7).max()
    return M.stato((close <= mn) & (close > close.rolling(200).mean()), close >= mx)


def versioni():
    spy, qqq = M.dati("SPY"), M.dati("QQQ")
    s, q = M.voluta_da(segnale(spy["Close"])), M.voluta_da(segnale(qqq["Close"]))
    par = {"giorni": 7, "filtro": 200}
    return [dict(nome="V1", titolo="doppio 7 SPY", d=spy, voluta=s, base=0.0, parametri=dict(par, mercato="SPY", forma="base")),
            dict(nome="V2", titolo="SPY sempre + 100% a debito", d=spy, voluta=1 + s, base=1.0, parametri=dict(par, mercato="SPY", forma="100+100")),
            dict(nome="V3", titolo="doppio 7 QQQ", d=qqq, voluta=q, base=0.0, parametri=dict(par, mercato="QQQ", forma="base"))]


if __name__ == "__main__":
    if sys.argv[1:] == ["conta"]:
        for v in versioni():
            e = v["voluta"] > v["base"]
            n = e & ~e.shift(1, fill_value=False)
            print(v["nome"], "ingressi 16-24:", int(n.loc["2016":].sum()), "prima:", int(n.loc[:"2015"].sum()), "dentro:", round(float(e.loc["2016":].mean()), 3))
    else:
        M.valuta(239, Path(__file__).parent, versioni(), info_1993=True, note="Il segnale si conosce a chiusura fatta: l'ordine è all'apertura dopo, non alla chiusura come nel libro.")
