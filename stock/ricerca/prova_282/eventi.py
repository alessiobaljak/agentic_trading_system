"""Prova 282: tutti gli eventi (nessun rendimento), il conteggio per anno e il controllo con l'elenco di NYSE su tutte le sedute 2020-2024 (AMBIGUITA 22).
Uso: python3 -m stock.ricerca.prova_282.eventi conta | elenchi | censimento"""
import io, os, sys, time
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.scarica import candidati
from stock.ricerca.prova_282.pause import serie_giorno, buchi_spy, prima_pausa, valida, minuto
from stock.ricerca.prova_282.elenco import URL


def conta():
    u, c = candidati()
    R = []
    mancanti = 0
    for g, x in c.groupby("data"):
        f = D / "minuti" / f"{g:%Y%m%d}.parquet"
        S = serie_giorno(pd.read_parquet(f))
        merc = buchi_spy(S)
        for r in x.itertuples():
            if r.simbolo not in S:
                mancanti += 1
                continue
            s = S[r.simbolo]
            tu = prima_pausa(s, merc)
            if not tu:
                continue
            m, o, l, cc = s
            t, up = tu
            ok = valida(s, tu, r.ref)
            i = int(np.flatnonzero(m == up)[0])
            e = po = pc = basso = None
            mc = None
            if i + 1 < len(m):
                e, po = int(m[i + 1]), float(o[i + 1])
                k = np.flatnonzero(m >= min(e + 60, 955))
                k = k[k > i]
                pc, mc = (float(o[k[0]]), int(m[k[0]])) if len(k) else (float(cc[-1]), int(m[-1]))
                basso = float(l[i + 1:].min())
            R.append((g, r.simbolo, r.col, t, up, ok, e, po, pc, mc, basso, r.c_r, r.posto, r.uscita_borsa))
    d = pd.DataFrame(R, columns=["data", "simbolo", "col", "t", "u", "valida", "e", "p_in", "p_c", "m_c", "basso", "c_r", "posto", "uscita_borsa"])
    d.to_parquet(D / "pause.parquet", index=False)
    ev = d[d.valida & d.e.notna()]
    print("candidati", len(c), "| senza barre al minuto", mancanti, "| pause riconosciute", len(d), "| eventi validi", len(ev), "| pause valide senza barra dopo", int((d.valida & d.e.isna()).sum()))
    t = ev.groupby(ev.data.dt.year).agg(eventi=("col", "size"), usciti=("uscita_borsa", "sum"), giorni=("data", "nunique"))
    t.to_csv(QUI / "eventi_per_anno.csv")
    print(t.T.to_string())
    print("marzo 2020:", int(((ev.data >= "2020-03-01") & (ev.data <= "2020-03-31")).sum()))


def elenchi():
    """Elenco di NYSE per tutte le sedute 2020-2024, una richiesta ogni 1,2 secondi."""
    dest = D / "nyse"
    K = sedute()
    K = K[(K >= "2020-01-01") & (K <= FINE)]
    t0 = time.time()
    for n, g in enumerate(K):
        f = dest / f"{g:%Y%m%d}.csv"
        if not f.exists():
            for k in range(8):
                r = requests.get(URL, params=dict(haltDateFrom=f"{g:%Y-%m-%d}", haltDateTo=f"{g:%Y-%m-%d}"), headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60)
                time.sleep(1.2)
                if r.status_code == 200:
                    break
                if r.status_code in (401, 403):
                    raise SystemExit(f"l'elenco non risponde: {r.status_code}, mi fermo")
                time.sleep(10)
            r.raise_for_status()
            f.write_bytes(r.content)
        if n % 100 == 0 or n == len(K) - 1:
            (QUI / "avanzamento_elenchi.txt").write_text(f"{n + 1}/{len(K)} {round(time.time() - t0)} s\n")
    print("elenchi", len(K), "giorni")


def censimento():
    u, c = candidati()
    d = pd.read_parquet(D / "pause.parquet")
    K = sedute()
    K = K[(K >= "2020-01-01") & (K <= FINE)]
    U = {g: x.set_index("simbolo").ref.to_dict() for g, x in u[u.data.isin(K)].groupby("data")}
    nostre = {}
    for r in d[d.valida & d.data.isin(K)].itertuples():
        nostre.setdefault(r.data, {})[r.simbolo] = int(r.t)
    ric = ric_si = el = el_si = 0
    anni = {}
    casi = []
    senza_elenco = 0
    for g in K:
        testo = (D / "nyse" / f"{g:%Y%m%d}.csv").read_text()
        L = pd.read_csv(io.StringIO(testo), dtype=str)
        L = L[(L.Reason == "LULD pause") & (L["Halt Date"] == f"{g:%Y-%m-%d}")]
        if not len(L):
            senza_elenco += 1
        L = pd.DataFrame(dict(sim=L.Symbol, h=L["Halt Time"].map(minuto), giorno=L["Resume Date"], ripresa=L["NYSE Resume Time"]))
        ref = U.get(g, {})
        mie = nostre.get(g, {})
        a = anni.setdefault(g.year, [0, 0, 0, 0])
        for s, t in mie.items():
            ok = bool((abs(L[L.sim == s].h - t) <= 3).any())
            a[0] += ok
            a[1] += 1
            if not ok:
                casi.append((f"{g:%Y-%m-%d}", "riconosciuta non in elenco", s, t, ""))
        x = L[L.sim.isin(set(ref))]
        f = D / "minuti" / f"{g:%Y%m%d}.parquet"
        if not len(x) or not f.exists():
            continue
        S = serie_giorno(pd.read_parquet(f))
        for s, y in x.sort_values("h").groupby("sim"):
            if s not in S:
                continue                                    # non candidato: il minimo del giorno non arriva a -8%, quindi nemmeno prima della riapertura
            m, o, l, cc = S[s]
            for r in y.itertuples():
                prima = np.flatnonzero(m <= r.h)
                if not len(prima):
                    continue
                t = m[prima[-1]]
                k = np.flatnonzero(m <= t - 5)
                if not (len(k) and cc[prima[-1]] < o[k[-1]]):
                    continue                                # pausa al rialzo (o senza cinque minuti prima)
                if r.giorno == f"{g:%Y-%m-%d}" and isinstance(r.ripresa, str):
                    v = minuto(r.ripresa)
                    if 585 <= v <= 930 and (m < v).any() and l[m < v].min() <= 0.92 * ref[s]:
                        ok = s in mie and abs(mie[s] - r.h) <= 3
                        a[2] += ok
                        a[3] += 1
                        if not ok:
                            casi.append((f"{g:%Y-%m-%d}", "in elenco non ritrovata", s, int(r.h), mie.get(s, "")))
                break                                       # solo la prima pausa al ribasso del giorno
    t = pd.DataFrame(anni, index=["riconosciute_in_elenco", "riconosciute", "elenco_ritrovate", "elenco"]).T
    t.loc["totale"] = t.sum()
    t["quota_riconosciute"] = t.riconosciute_in_elenco / t.riconosciute
    t["quota_ritrovate"] = t.elenco_ritrovate / t.elenco
    t.to_csv(QUI / "controllo_censimento.csv")
    pd.DataFrame(casi, columns=["giorno", "caso", "simbolo", "nostro_o_elenco", "altro"]).to_csv(QUI / "controllo_censimento_casi.csv", index=False)
    print(t.round(3).to_string())
    print("sedute senza pause in elenco:", senza_elenco)


if __name__ == "__main__":
    {"conta": conta, "elenchi": elenchi, "censimento": censimento}[sys.argv[1]]()
    sys.stdout.flush()
    os._exit(0)
