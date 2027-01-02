"""Controllo dell'universo: immagini per anno, prima decisione, nomi che sembrano fondi, quota di salite, punti accesi."""
import comune as K
import numpy as np, pandas as pd

S = np.load(K.P + "vero/S.npz"); T = np.load(K.P + "vero/tavole.npz"); F = np.load(K.P + "vero/F.npz")
anno = S["data"].astype("datetime64[Y]").astype(int) + 1970
print("azioni per anno:", {int(a): int((anno == a).sum()) for a in np.unique(anno)})
print("prima decisione", S["data"].min(), "ultima", S["data"].max(), "| azioni a settimana min/max", np.bincount(S["g"])[np.unique(S["g"])].min(), np.bincount(S["g"]).max())
print("salite: azioni %.3f fondi %.3f | etichette mancanti %d" % ((S["y"][S["y"] >= 0] == 1).mean(), F["y"].mean(), int((S["y"] < 0).sum())))
sim = pd.Series(T["colonne"]).str.split("~").str[0]
el = pd.read_csv(K.D + "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
nome = sim.map(el.nome).fillna("")
quante = np.bincount(S["serie"], minlength=len(sim))
sospetti = np.flatnonzero(nome.str.contains(r"\bETF\b|\bETN\b|\bFund\b|Index|ProShares|Direxion|iShares|SPDR", regex=True))
print("nomi di oggi da fondo: serie", len(sospetti), "immagini", int(quante[sospetti].sum()), "esempi", [(sim[i], int(quante[i])) for i in sospetti[np.argsort(-quante[sospetti])][:8]])
print("serie senza nome oggi:", int((nome == "").sum()), "| immagini loro", int(quante[(nome == "").to_numpy()].sum()))
img = np.unpackbits(S["img"][::97], axis=1).reshape(-1, 64, 60)
print("punti accesi per immagine: media %.0f, minimo %d" % (img.sum((1, 2)).mean(), img.sum((1, 2)).min()))
