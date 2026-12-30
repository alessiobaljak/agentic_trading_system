"""Prova 238: bande di Bollinger. Uso: python3 -m stock.ricerca.prova_238.prova [conta]"""
import sys
from pathlib import Path

from stock.ricerca.prova_238 import motore as M


def segnale(close):
    m20 = close.rolling(20).mean()
    bassa = m20 - 2 * close.rolling(20).std(ddof=0)
    return M.stato((close < bassa) & (close > close.rolling(200).mean()), close > m20)


def versioni():
    spy, qqq = M.dati("SPY"), M.dati("QQQ")
    s, q = M.voluta_da(segnale(spy["Close"])), M.voluta_da(segnale(qqq["Close"]))
    par = {"media": 20, "scarti": 2, "filtro": 200}
    return [dict(nome="V1", titolo="SPY sempre + 100% a debito", d=spy, voluta=1 + s, base=1.0, parametri=dict(par, mercato="SPY", forma="100+100")),
            dict(nome="V2", titolo="regola base SPY", d=spy, voluta=s, base=0.0, parametri=dict(par, mercato="SPY", forma="base")),
            dict(nome="V3", titolo="regola base QQQ", d=qqq, voluta=q, base=0.0, parametri=dict(par, mercato="QQQ", forma="base"))]


if __name__ == "__main__":
    if sys.argv[1:] == ["conta"]:
        for v in versioni():
            e = v["voluta"] > v["base"]
            n = e & ~e.shift(1, fill_value=False)
            print(v["nome"], "ingressi 16-24:", int(n.loc["2016":].sum()), "prima:", int(n.loc[:"2015"].sum()), "dentro:", round(float(e.loc["2016":].mean()), 3))
    else:
        M.valuta(238, Path(__file__).parent, versioni(), info_1993=True, note="Pochi ingressi: la forza statistica del segnale è limitata.")
