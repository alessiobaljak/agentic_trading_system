import csv,glob,re
for f in sorted(glob.glob("/home/user/agentic_trading_system/stock/ricerca/prova_1[2-5]*/varianti.csv")):
    r=list(csv.DictReader(open(f))); 
    if not r: continue
    c=r[0].keys(); g=lambda *p:[k for k in c if k and all(x in k for x in p)]
    ds=[k for k in g("discesa") if "spy" in k]; dc=[k for k in g("discesa") if "spy" not in k]; an=[k for k in g("annuo") if "spy" not in k]; as_=[k for k in g("annuo") if "spy" in k]; cr=g("criterio")
    if not(ds and dc and an and as_ and cr): print(f.split("/")[-2],"colonne mancanti"); continue
    n=0
    for x in r:
        try: n+= abs(float(x[dc[0]])-float(x[ds[0]]))<2e-5 and float(x[an[0]])>float(x[as_[0]]) and x[cr[0]].lower() in("false","no")
        except ValueError: pass
    print(f.split("/")[-2],"righe",len(r),"pari, sopra lo SPY e 'no':",n)
