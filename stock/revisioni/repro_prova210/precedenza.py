"""Revisione della prova 210: per ogni offerta le frasi del prospetto sulla precedenza sotto 100 azioni e sui limiti per chi vive fuori dagli Stati Uniti."""
import glob, re, sys
D = "/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/sec/"
N = "MCD06 HAL07 PG08 PFE13 DHR15 GE15 BAX16 LMT16 PG16 CBS17 FTV18 LLY19 DHR19 MCK20 ECL20 DD20 MMM22 JNJ23 CMI24".split()
P = {"dispari": r"(fewer|less) than 100 shares|odd[- ]lots?", "estero": r"(non-U\.S\.|outside (of )?the United States|other than the United States|European Economic Area|Switzerland|Italy|qualified investors)"}
def testo(n):
    t = ""
    for f in sorted(glob.glob(D + n + "_*_424*")):
        if n == "CMI24" and "2024-03-07" not in f or n == "DHR15" and "05-14" not in f or n == "PFE13" and "05-30" in f or n == "GE15" and "11-09" not in f: continue
        t += " " + re.sub(r"\s+", " ", open(f).read())
    return t
if __name__ == "__main__":
    che, quali = sys.argv[1], sys.argv[2:] or N; W = int(400)
    for n in quali:
        t = testo(n); fine = -1; k = 0
        for m in re.finditer(P[che], t, re.I):
            if m.start() < fine or k >= 40: continue
            s = t[max(0, m.start() - 200):m.end() + W]; fine = m.end() + W; k += 1; print(f"[{n} {m.start()/len(t):.2f}] {s}\n")
        print("==", n, "caratteri", len(t), "brani", k)
