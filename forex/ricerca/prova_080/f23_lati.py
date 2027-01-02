"""Famiglia 23: controllo del prezzo di vendita attorno alle 16:02 di Londra: chi compra e chi vende guadagnano lo stesso? Per gruppo di coppie e minuto d'uscita."""
from forex.ricerca.prova_080.f19_stadi import *
if __name__ == "__main__":
    F = lg(961) - lg(930); z = zeta(F)
    for nome, cc in (("principali", PRINCIPALI), ("incroci", INCROCI), ("scand", ["USDSEK", "USDNOK", "EURSEK", "EURNOK"]), ("emergenti", ["USDMXN", "USDZAR", "USDPLN", "USDHUF", "USDCZK", "EURPLN", "EURHUF", "EURCZK", "ZARJPY"]), ("singapore", ["USDSGD", "SGDJPY"])):
        J = [ix[c] for c in cc]
        for u in (965, 980, 1080, 1440 + 540):
            y = (lg(u) if u < 1440 else dopo(lg(u - 1440))) - lg(962); r = []
            for lato in (1, -1):
                q = IN[:, None] & (z[:, J] * -lato >= 1) & np.isfinite(y[:, J]); r.append((int(q.sum()), round(float((lato * y[:, J])[q].mean() * 1e4), 2)))
            print(f"{nome:12s} uscita {u % 1440 // 60}:{u % 60:02d}", "compra", r[0], "vende", r[1], "media di tutti i giorni", round(float(np.nanmean(y[IN][:, J]) * 1e4), 2))
