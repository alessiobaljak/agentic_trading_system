"""Prova 080: pannello a un minuto (apertura del minuto, ultimo prezzo al massimo 3 minuti prima) per giorno e minuto di Londra, tutte le coppie."""
from multiprocessing import Pool
from forex.ricerca.prova_080.motore import *
F1 = DOVE / "min1.npy"
IST = (GG.to_numpy("datetime64[ns]")[:, None] + np.arange(1440)[None] * np.timedelta64(60, "s").astype("timedelta64[ns]"))
def una(j):
    q = pd.DatetimeIndex(IST.ravel()).tz_localize("Europe/London", nonexistent="NaT", ambiguous="NaT").tz_convert("UTC").tz_localize(None)
    d = ar.minuti(TUTTE[j], ar.STORIA)["o"]; d.index = d.index.as_unit("ns"); p = d.index.searchsorted(q); v = d.to_numpy(); t = d.index.asi8; qq = q.asi8; p = np.minimum(p, len(t) - 1)
    k = np.where((t[p] == qq), p, p - 1); k = np.maximum(k, 0); eta = qq - t[k]; x = np.where((eta >= 0) & (eta <= 3 * 60 * 10 ** 9), v[k], np.nan).astype("f4"); return j, x.reshape(IST.shape)
if __name__ == "__main__":
    M = np.lib.format.open_memmap(F1, "w+", "f4", (len(GG), 1440, 48))
    with Pool(2) as p:
        for j, x in p.imap_unordered(una, range(48)): M[:, :, j] = x
    M.flush(); print(np.isnan(M[:, 600]).mean(0).round(2))
