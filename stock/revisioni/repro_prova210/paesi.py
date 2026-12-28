"""Revisione della prova 210: il paragrafo di ogni prospetto su chi vive fuori dagli Stati Uniti (testo copiato in paesi.txt)."""
import re, precedenza as p
R = r"only qualified investors|only available to, Qualified|persons in member states of the European Economic Area|to qualified investors|ability of any non-U\.S\.|taken any action under non-U\.S\.|None of [^.]{0,80} ha(?:s|ve) taken any action|certify|must not be acted on"
out = []
for n in p.N:
    t = p.testo(n); last = -9999; k = 0
    for m in re.finditer(R, t):
        if m.start() - last < 1200 or k > 4: continue
        last = m.start(); k += 1; out.append(f"[{n}] …{t[max(0, m.start()-500):m.start()+900]}…")
    print(n, k, end="; ")
open("/home/user/agentic_trading_system/stock/revisioni/repro_prova210/paesi.txt", "w").write("\n\n".join(out))
