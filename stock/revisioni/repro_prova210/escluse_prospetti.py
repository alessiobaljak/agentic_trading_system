import re, scarica_sec as S
for n, sub, da, a in (("CBSO14", 1579877, "2014-06-05", "2014-07-15"), ("WYD07", 1381531, "2007-01-25", "2007-03-15")):
    r = [x for x in S.elenco(sub, "424B", da, a)] or S.elenco(sub, "S-4", da, a) or S.elenco(sub, "S-1", da, a); print(n, [(x[0], x[1]) for x in r], S.scarica(n + "p", r[:2], ("424", "S-4", "S-1", "PROSP")))
