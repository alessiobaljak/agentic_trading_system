"""Prova 370: la rete dello studio (figura 3, immagini di 20 giorni), addestramento riprendibile (un salvataggio a ogni giro) e punteggi.
Uso: python3 rete.py tutto      addestra 2016-2024 per i semi 1,2,3 saltando quello che c'e' gia' (dati/p370/modelli/), registro in dati/p370/addestra.log
Processori: 1 fino alle 14:00 UTC del 2/1/2027; dopo, 2 se il carico e' sotto 3 (si guarda a ogni giro)."""
import comune as K
import datetime as dt, os, sys, time
import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
ANNI, SEMI, GRUPPO, PASSO, PAZIENZA = range(2016, 2025), (1, 2, 3), 128, 1e-5, 2
M = K.P + "modelli/"


def processori():
    libero = dt.datetime.utcnow() >= dt.datetime(2027, 1, 2, 14) and os.getloadavg()[0] < 3
    n = 2 if libero else 1
    torch.set_num_threads(n)
    return n


def rete(seme):
    torch.manual_seed(seme)
    strati = []
    for prima, dopo, extra in ((1, 64, dict(stride=(3, 1), dilation=(2, 1), padding=(12, 1))), (64, 128, dict(padding=(2, 1))), (128, 256, dict(padding=(2, 1)))):
        strati += [nn.Conv2d(prima, dopo, (5, 3), **extra), nn.BatchNorm2d(dopo), nn.LeakyReLU(0.01), nn.MaxPool2d((2, 1))]
    r = nn.Sequential(*strati, nn.Flatten(), nn.Dropout(0.5), nn.Linear(46080, 2))
    for m in r:
        if isinstance(m, (nn.Conv2d, nn.Linear)):
            nn.init.xavier_uniform_(m.weight); nn.init.zeros_(m.bias)
    return r


def insieme(anno, cartella="vero/"):
    """Immagini ed etichette del modello dell'anno: fondi 1999-2015 piu' azioni dal 2016 con etichetta chiusa prima del 1/1/anno."""
    F = np.load(K.P + cartella + "F.npz"); S = np.load(K.P + cartella + "S.npz")
    limite = np.datetime64(f"{anno}-01-01")
    f = F["chiude"] < limite; s = (S["chiude"] < limite) & (S["y"] >= 0)
    X = np.concatenate([F["img"][f], S["img"][s]]); y = np.concatenate([F["y"][f], S["y"][s]]).astype(np.int64)
    return X, torch.from_numpy(y)


def lotto(X, idx, media, scarto):
    a = np.unpackbits(X[idx], axis=1).reshape(len(idx), 1, 64, 60).astype(np.float32)
    return (torch.from_numpy(a) - media) / scarto


def divisione(n, anno, seme):
    p = np.random.default_rng([seme, anno]).permutation(n)
    k = int(round(0.7 * n))
    return p[:k], p[k:]


def costanti(X, tr):
    p = float(np.mean([np.unpackbits(X[tr[a:a + 5000]], axis=1).mean() for a in range(0, len(tr), 5000)]))
    return p, float(np.sqrt(p * (1 - p)))


def scrivi(testo):
    with open(K.P + "addestra.log", "a") as f:
        f.write(dt.datetime.utcnow().strftime("%d/%m %H:%M:%S ") + testo + "\n")


def giro(r, ott, X, y, tr, media, scarto, anno, seme, n_giro, fino=None):
    torch.manual_seed(seme * 1_000_000 + anno * 100 + n_giro)          # dropout: ripresa identica
    ordine = tr[np.random.default_rng([seme, anno, n_giro]).permutation(len(tr))]
    r.train(); perdita = nn.CrossEntropyLoss(); somma = 0.0; n = 0
    for a in range(0, len(ordine) if fino is None else fino * GRUPPO, GRUPPO):
        idx = ordine[a:a + GRUPPO]
        if len(idx) < 2:
            break
        ott.zero_grad(set_to_none=True)
        l = perdita(r(lotto(X, idx, media, scarto)), y[idx]); l.backward(); ott.step()
        somma += float(l) * len(idx); n += len(idx)
    return somma / n


@torch.no_grad()
def valida(r, X, y, va, media, scarto):
    r.eval(); perdita = nn.CrossEntropyLoss(reduction="sum"); somma = 0.0
    for a in range(0, len(va), 512):
        idx = va[a:a + 512]
        somma += float(perdita(r(lotto(X, idx, media, scarto)), y[idx]))
    return somma / len(va)


@torch.no_grad()
def punteggi(r, anno, media, scarto, cartella="vero/"):
    """Probabilita' di salire delle immagini delle azioni delle decisioni dell'anno (NaN le altre)."""
    S = np.load(K.P + cartella + "S.npz")
    X = S["img"]; quali = np.flatnonzero(S["data"].astype("datetime64[Y]") == np.datetime64(str(anno)))
    out = np.full(len(X), np.nan, np.float32); r.eval()
    for a in range(0, len(quali), 512):
        idx = quali[a:a + 512]
        out[idx] = torch.softmax(r(lotto(X, idx, media, scarto)), 1)[:, 1].numpy()
    return out


def addestra(anno, seme):
    finito = M + f"punteggi_{anno}_{seme}.npy"
    if os.path.exists(finito):
        return
    stato = M + f"stato_{anno}_{seme}.pt"
    X, y = insieme(anno); tr, va = divisione(len(y), anno, seme); media, scarto = costanti(X, tr)
    r = rete(seme); ott = torch.optim.Adam(r.parameters(), lr=PASSO)
    n, meglio, attesa, migliore = 0, float("inf"), 0, None
    if os.path.exists(stato):
        c = torch.load(stato, weights_only=False)
        r.load_state_dict(c["rete"]); ott.load_state_dict(c["ott"]); n, meglio, attesa, migliore = c["giro"], c["meglio"], c["attesa"], c["migliore"]
    while attesa < PAZIENZA:
        n += 1; p = processori(); t0 = time.time()
        lt = giro(r, ott, X, y, tr, media, scarto, anno, seme, n); lv = valida(r, X, y, va, media, scarto)
        if lv < meglio:
            meglio, attesa, migliore = lv, 0, {k: v.clone() for k, v in r.state_dict().items()}
        else:
            attesa += 1
        torch.save(dict(rete=r.state_dict(), ott=ott.state_dict(), giro=n, meglio=meglio, attesa=attesa, migliore=migliore), stato + ".tmp")
        os.replace(stato + ".tmp", stato)
        scrivi(f"anno {anno} seme {seme} giro {n}: immagini {len(tr)}+{len(va)}, perdita {lt:.5f} / {lv:.5f}, attesa {attesa}, processori {p}, secondi {time.time() - t0:.0f}, memoria {K.memoria_massima()} GB")
    r.load_state_dict(migliore)
    np.save(finito, punteggi(r, anno, media, scarto))
    torch.save(dict(rete=migliore, media=media, scarto=scarto, giri=n), M + f"rete_{anno}_{seme}.pt")
    os.remove(stato)


if __name__ == "__main__":
    os.makedirs(M, exist_ok=True)
    if sys.argv[1:] == ["tutto"]:
        for seme in SEMI:
            for anno in ANNI:
                addestra(anno, seme)
        scrivi("FINITO")
