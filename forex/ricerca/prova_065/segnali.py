"""Prova 065, primo passo: affollamento, notizia fallita e percorso di ogni possibile operazione, una coppia alla volta.
Scrive in dati/p065/ (fuori dal repository): candidati.parquet, chiusure.parquet, affollamento.parquet.
Uso: python3 -m forex.ricerca.prova_065.segnali [COPPIA ...]   (senza coppie: tutte le 29, e il cambio in dollari)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p065"
NY = "America/New_York"
COPPIE = sorted(["EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "NZDUSD", "USDCAD", "USDMXN"] + INCROCI)
BANCHE = {"USD": ("FED", "America/New_York"), "EUR": ("BCE", "Europe/Berlin"), "GBP": ("BOE", "Europe/London"), "JPY": ("BOJ", "Asia/Tokyo"),
          "AUD": ("RBA", "Australia/Sydney"), "CHF": ("SNB", "Europe/Zurich")}
RITARDI = [(pd.Timestamp("2018-12-01"), pd.Timestamp("2019-03-08")), (pd.Timestamp("2023-01-31"), pd.Timestamp("2023-03-21"))]
MIN5 = pd.Timedelta(minutes=5)


def indici() -> pd.DataFrame:
    """Indice a 156 settimane per valuta; l'indice delle righe è il primo giorno in cui si usa."""
    d = pd.read_csv(DATI / "cot.csv", parse_dates=["data"])
    out = {}
    for v, g in d.groupby("valuta"):
        g = g.set_index("data").sort_index()
        n = (g["noncomm_positions_long_all"] - g["noncomm_positions_short_all"]) / g["open_interest_all"]
        lo, hi = n.rolling(156, min_periods=104).min(), n.rolling(156, min_periods=104).max()
        x = (100 * (n - lo) / (hi - lo)).dropna()
        x.index = x.index + pd.to_timedelta(7 - x.index.dayofweek, unit="D")
        out[v] = x
    return pd.DataFrame(out).sort_index()


def indice_coppia(coppia, ind, giorni):
    """Col dollaro: indice della coppia. Incroci: differenza fra i due indici. Restituisce valori e soglia di metà."""
    u = ind.reindex(giorni, method="ffill")
    a, b = coppia[:3], coppia[3:]
    if b == "USD":
        return u[a], 50.0
    if a == "USD":
        return 100 - u[b], 50.0
    return u[a] - u[b], 0.0


def in_ritardo(g):
    m = np.zeros(len(g), bool)
    for a, b in RITARDI:
        m |= (g >= a) & (g <= b)
    return m


def annunci(coppia):
    """Orari degli annunci delle banche delle due valute: in ora di New York, senza fuso."""
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    out = []
    for v in (coppia[:3], coppia[3:]):
        if v in BANCHE:
            nome, zona = BANCHE[v]
            x = d[d["banca"] == nome]
            t = pd.to_datetime(x["data"] + " " + x["ora_locale"]).dt.tz_localize(zona).dt.tz_convert(NY).dt.tz_localize(None)
            out += list(t)
    return pd.DatetimeIndex(sorted(set(out)))


def notizie_forti(coppia, utc, ny):
    """Vero nei 5 minuti dopo un dato forte o un annuncio (README, ore con la spesa per 3)."""
    def finestra(ora, h, m):
        x = ora.hour * 60 + ora.minute - (h * 60 + m)
        return (x >= 0) & (x < 5)
    u = utc.tz_localize("UTC")
    londra = u.tz_convert("Europe/London")
    franco = u.tz_convert("Europe/Berlin")
    f = finestra(ny, 8, 30) | finestra(ny, 10, 0) | finestra(ny, 14, 0) | finestra(londra, 12, 0)
    f |= np.where(londra.year >= 2020, finestra(londra, 7, 0), finestra(londra, 9, 30))
    f |= np.where(ny < pd.Timestamp("2022-07-01"), finestra(franco, 13, 45), finestra(franco, 14, 15))
    for t in annunci(coppia):
        i, j = ny.searchsorted(t), ny.searchsorted(t + MIN5)
        f[i:j] = True
    return f


def ultimo_prima(ny, c, istanti):
    """Chiusura dell'ultimo minuto cominciato fra T-5 e T-1, altrimenti vuoto."""
    i = ny.searchsorted(istanti) - 1
    out = np.full(len(istanti), np.nan)
    ok = i >= 0
    ok[ok] = (istanti[ok] - ny[i[ok]]) <= MIN5
    out[ok] = c[i[ok]]
    return out


def coppia_intera(coppia, ind):
    m = dati.minuti(coppia, range(2015, 2025))
    utc = m.index.as_unit("ns")
    ny = utc.tz_localize("UTC").tz_convert(NY).tz_localize(None)
    assert ny.is_monotonic_increasing
    o, h, l, c = (m[k].to_numpy() for k in "ohlc")
    del m
    gm = (ny + pd.Timedelta(hours=7)).normalize()
    conta = pd.Series(1, index=gm).groupby(level=0).size()
    giorni = conta[(conta.index.dayofweek < 5) & (conta >= 60)].index
    forti = notizie_forti(coppia, utc, ny)
    d_n = spese.differenza(coppia, utc)
    d_f = spese.differenza(coppia, utc, forti)
    s = spese.scarto(coppia)
    chiusura = pd.Series(c, index=gm).groupby(level=0).last().reindex(giorni)
    ieri = chiusura.shift(1)
    inizio = ny.searchsorted(giorni - pd.Timedelta(hours=7))
    fine = ny.searchsorted(giorni + pd.Timedelta(hours=16))
    tutto = ny.searchsorted(giorni + pd.Timedelta(hours=17))
    vuoto = lambda: pd.Series(np.nan, index=giorni)
    alto, basso, alto_i, basso_i = vuoto(), vuoto(), vuoto(), vuoto()
    for k, g in enumerate(giorni):
        a, b, z = inizio[k], fine[k], tutto[k]
        if b > a:
            alto.iloc[k], basso.iloc[k] = h[a:b].max(), l[a:b].min()
        alto_i.iloc[k], basso_i.iloc[k] = h[a:z].max(), l[a:z].min()
    p1559 = pd.Series(ultimo_prima(ny, c, giorni + pd.Timedelta(hours=16)), index=giorni)
    resa = p1559 / ieri - 1
    indice, meta = indice_coppia(coppia, ind, giorni)
    folla = {}
    for nome, alta in (("A", 40.0), ("C", 30.0)):                      # distanza dalla metà
        soglia = alta if meta == 50 else 2 * alta
        folla[nome] = pd.Series(np.where(indice - meta >= soglia, 1, np.where(indice - meta <= -soglia, -1, 0)), index=giorni)

    memo = {}

    def finestra(ora, minuto):
        """Movimento di 30 minuti che comincia a quell'ora di New York, per tutti i giorni, e il suo 80° percentile precedente."""
        if (ora, minuto) not in memo:
            base = giorni - pd.Timedelta(days=1) if ora >= 17 else giorni
            t0 = base + pd.Timedelta(hours=ora, minutes=minuto)
            r = ultimo_prima(ny, c, t0 + pd.Timedelta(minutes=30)) / ultimo_prima(ny, c, t0) - 1
            r = pd.Series(r, index=giorni)
            memo[(ora, minuto)] = (r, r.abs().rolling(250, min_periods=100).quantile(0.8).shift(1))
        return memo[(ora, minuto)]

    conferma = {k: pd.Series(False, index=giorni) for k in folla}
    banca = {k: pd.Series(False, index=giorni) for k in folla}
    for ora, minuto in ((8, 30), (10, 0)):
        r, q = finestra(ora, minuto)
        for k, f in folla.items():
            conferma[k] |= (f * r > q) & (f != 0)
    for t in annunci(coppia):
        if pd.Timedelta(hours=15) < t - t.normalize() < pd.Timedelta(hours=17) or t - t.normalize() == pd.Timedelta(hours=17):
            continue
        g = (t + pd.Timedelta(hours=7)).normalize()
        if g not in giorni:
            continue
        r, q = finestra(t.hour, t.minute)
        for k, f in folla.items():
            if f[g] != 0 and f[g] * r[g] > q[g]:
                conferma[k][g] = True
                banca[k][g] = True

    segnali = {}
    for ver, k in (("A", "A"), ("C", "C")):
        f = folla[k]
        segnali[ver] = (f, conferma[k] & (f * resa < 0))
    f = folla["A"]
    prima_alto = alto_i.rolling(20).max().shift(1)
    prima_basso = basso_i.rolling(20).min().shift(1)
    rottura = ((f == 1) & (alto > prima_alto)) | ((f == -1) & (basso < prima_basso))
    segnali["B"] = (f, rottura & (f * resa < 0))

    cal = giorni.intersection(dati.calendario())
    ritardo = pd.Series(in_ritardo(giorni), index=giorni)
    righe, mancati, conti = [], {}, []
    ultimo = ny.searchsorted(pd.Timestamp("2024-12-31 17:00")) - 1
    for ver, (f, fallita) in segnali.items():
        valido = f.reindex(cal).ne(0) & ~ritardo.reindex(cal)
        for anno in range(2016, 2025):
            q = cal[cal.year == anno]
            conti.append((coppia, ver, anno, int(f.reindex(q).ne(0).sum()), int(fallita.reindex(q).sum()), int((fallita & ~ritardo).reindex(q).sum())))
        scelti = cal[(fallita.reindex(cal) & valido).to_numpy()]
        mancati[ver] = 0
        for g in scelti:
            k = giorni.get_loc(g)
            j0 = ny.searchsorted(g + pd.Timedelta(hours=16))
            if j0 >= len(ny) or ny[j0] >= g + pd.Timedelta(hours=16, minutes=5) or np.isnan(alto[g]):
                mancati[ver] += 1
                continue
            lato = -int(f[g])
            d_e = float(d_n[j0])
            entrata = o[j0] * (1 + d_e) * (1 + s) if lato == 1 else o[j0] * (1 - s)
            livello = float(basso[g]) if lato == 1 else float(alto[g]) * (1 + d_e)
            distanza = abs(entrata - livello) / entrata
            # uscita per posizioni: primo giorno dopo, fuori dai ritardi, con l'indice a metà
            dopo = giorni[k + 1:]
            x = f[g] * (indice.reindex(dopo) - meta)
            ok = dopo[((x <= 0) & ~ritardo.reindex(dopo)).to_numpy()]
            jx, motivo = None, "fine"
            if len(ok):
                j = ny.searchsorted(ok[0] + pd.Timedelta(hours=16))
                if j <= ultimo:
                    jx, motivo = j, "posizioni"
            stop_fino = jx if jx is not None else ultimo + 1
            # protezione, dal minuto d'entrata
            if lato == 1:
                tocca = l[j0:stop_fino] <= livello
            else:
                tocca = h[j0:stop_fino] * (1 + d_f[j0:stop_fino]) >= livello
            n = int(np.argmax(tocca)) if tocca.any() else None
            if n is None and jx is not None:
                aperto = o[jx] <= livello if lato == 1 else o[jx] * (1 + d_f[jx]) >= livello
                if aperto:
                    n = jx - j0
            slittata = 0
            if n is not None:
                j = j0 + n
                motivo = "protezione"
                pesante = bool(forti[j])
                s_u = s * (3 if pesante else 1)
                extra = max(0.0, float(d_f[j]) - d_e) if pesante else 0.0
                if lato == 1:
                    rif = min(livello, o[j])
                    uscita = rif * (1 - s_u) * (1 - extra)
                    lordo = rif / o[j0] - 1
                else:
                    salto = o[j] * (1 + d_f[j])
                    if salto >= livello:
                        base, rif = salto, o[j]
                    else:
                        base, rif, = livello * (1 + extra), livello / (1 + d_e)
                    uscita = base * (1 + s_u)
                    lordo = -(rif / o[j0] - 1)
            else:
                j = jx if jx is not None else ultimo
                rif = o[j] if motivo == "posizioni" else c[j]
                uscita = rif * (1 - s) if lato == 1 else rif * (1 + d_e) * (1 + s)
                lordo = lato * (rif / o[j0] - 1)
                if motivo == "posizioni":
                    slittata = int(ny[j] >= ok[0] + pd.Timedelta(hours=16, minutes=5))
            righe.append((coppia, ver, g, utc[j0], utc[j], (ny[j] + pd.Timedelta(hours=7)).normalize(), lato, entrata, uscita, livello, distanza, motivo,
                          lordo, lato * (uscita / entrata - 1), d_e, bool(forti[j]) if motivo == "protezione" else False, slittata, bool(banca[ver if ver == "C" else "A"][g]) and ver != "B"))
    col = "coppia versione giorno t_entrata t_uscita giorno_uscita lato entrata uscita livello distanza motivo lordo netto_prezzi differenza pesante slittata da_banca".split()
    extra = pd.DataFrame(conti, columns="coppia versione anno affollati fallite fallite_usabili".split())
    ch = pd.DataFrame({"coppia": coppia, "giorno": giorni, "c": chiusura.to_numpy()})
    ch = ch[ch["giorno"] >= "2015-12-01"]
    ch["d_sera"] = spese.differenza(coppia, (ch["giorno"] + pd.Timedelta(hours=16)).dt.tz_localize(NY).dt.tz_convert("UTC").dt.tz_localize(None))
    return pd.DataFrame(righe, columns=col), ch, extra, mancati


def main():
    coppie = sys.argv[1:] or COPPIE
    ind = indici()
    tutti, chiusure, conti = [], [], []
    for coppia in coppie:
        r, ch, n, mancati = coppia_intera(coppia, ind)
        tutti.append(r)
        chiusure.append(ch)
        conti.append(n.assign(mancata_entrata=n["versione"].map(mancati)))
        print(coppia, dict(r.groupby("versione").size()), "mancate", mancati, flush=True)
    suff = "" if not sys.argv[1:] else "_prova"
    pd.concat(tutti).to_parquet(DATI / f"candidati{suff}.parquet")
    pd.concat(chiusure).to_parquet(DATI / f"chiusure{suff}.parquet")
    pd.concat(conti).to_parquet(DATI / f"affollamento{suff}.parquet")


if __name__ == "__main__":
    main()
