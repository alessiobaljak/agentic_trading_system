"""Famiglia 31: a che ora conviene riguardare le posizioni dopo il cambio di Londra (un solo secondo stadio), con una o due grandezze."""
from forex.ricerca.prova_080.f30_stadi_imparati import *
if __name__ == "__main__":
    u = 540; Y = lambda e: lm(1440 + u) - lm(e); dal = lambda e, da: lg(e - 1) - lg(da); a0 = alfa_stadio([dal(962, 930)], Y(962))[0]; J = TUTTE_BU
    for e in range(975, 1245, 15):
        a1, W = alfa_stadio([dal(e, 930)], Y(e)); a2, _ = alfa_stadio([dal(e, 930), dal(e, e - 31)], Y(e)); a3, W3 = alfa_stadio([dal(962, 930), dal(e, 962)], Y(e)); r = []
        for a in (a1, a2, a3): v = giudica(*corsa([a0, a], [962, e], u, J, av=15)); r.append((v["sh_netto"], v["anno"], v["dd"], [float(x) for x in v["anni"][:5]]))
        v = giudica(*corsa([np.where(np.abs(a0) > 0, a0, 0), np.zeros_like(a0)], [962, e], u, J, av=15)); print(f"{e // 60}:{e % 60:02d}", "una:", *r[0], "| due:", *r[1], "| separate:", *r[2], "| chiudere tutto:", v["sh_netto"], flush=True)
