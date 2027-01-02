"""26 errori messi apposta su copie di stock/demo2: i test li vedono? Circa 5 minuti, nessuna rete."""
import shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
B=Path(tempfile.mkdtemp()); R=Path(__file__).resolve().parents[3]
base=B/"base2"; shutil.rmtree(base,ignore_errors=True)
subprocess.run([sys.executable,"-m","stock.demo2.macchina.pacchetto","--copia",str(base)],cwd=R,check=True,capture_output=True)
shutil.copytree(R/"stock/demo2",base/"stock/demo2",dirs_exist_ok=True,ignore=shutil.ignore_patterns("__pycache__"))
e=(R/"stock/demo2/esegui.py").read_text(); a=(R/"stock/demo2/macchina/avvia.py").read_text()
M=[
("in volo sul fondo ferma tutto",e,'(guai_fondo if sim == PARCHEGGIO else blocchi).append(motivo)','blocchi.append(motivo)'),
("in volo sul fondo dimenticato",e,'(guai_fondo if sim == PARCHEGGIO else blocchi).append(motivo)','(note if sim == PARCHEGGIO else blocchi).append(motivo)'),
("ordini aperti sullo SPY ignorati",e,'if len(aperti) > len(sul_fondo):','if False:'),
("ordini aperti sul fondo ignorati",e,'if sul_fondo and not guai_fondo:','if False:'),
("quote rimaste perse",e,'if sum(avevano.values()) > 0:','if False:'),
("fondo rifiutato fa cadere il giro",e,'            if sim != PARCHEGGIO:\n                raise\n            r["stato"] = f"esito','            raise\n            r["stato"] = f"esito'),
("SPY rifiutato non fa cadere il giro",e,'            if sim != PARCHEGGIO:\n                raise\n            r["stato"] = f"esito','            r["stato"] = f"esito'),
("prezzo del fondo non controllato",e,'controlla_prezzo_fondo(prezzi[sim], prezzo_noto(noti, sim), g)','pass'),
("scarto al 60%",e,'SCARTO_PREZZO_FONDO = 0.02','SCARTO_PREZZO_FONDO = 0.95'),
("prezzo vecchio ferma la vendita di tutto",e,'vende_tutto = sim == PARCHEGGIO and v["lato"] == "sell" and v["finale"] == 0','vende_tutto = False'),
("prezzo vecchio non ferma neanche gli acquisti",e,'vende_tutto = sim == PARCHEGGIO and v["lato"] == "sell" and v["finale"] == 0','vende_tutto = sim == PARCHEGGIO'),
("quote del fondo che non tornano ignorate",e,'if abs(parti - posizione) <= TOLLERANZA_FONDO:','if True:'),
("prezzo che non serve da' allarme",e,'        if not v["qta"]:\n            return per_sim[sim]\n',''),
("doppione sul fondo ignorato",e,'else per_ordine[sim]["prezzo"]) + per_ordine[sim]["gia"]','else per_ordine[sim]["prezzo"])'),
("prezzo vecchio dello SPY ignorato",e,'            b, c = c + gia + b, []','            b, c = gia + b, []'),
("doppione dello SPY ignorato",e,'            b, c = c + gia + b, []','            b, c = c + b, []'),
("limite di eta' tolto",e,'PREZZO_VECCHIO_FONDO_MIN = 120','PREZZO_VECCHIO_FONDO_MIN = 99999'),
("potere speso non tolto",e,'potere - speso','potere'),
("compra il fondo con lo SPY non venduto",e,'if abs(float(p["quote"])) > 1e-9:\n                vol[s] = tiene','if False:\n                vol[s] = tiene'),
("riconcilia sul campo sbagliato",e,'volo.get("ferme", ()), campo_di(sim))','volo.get("ferme", ()), "quote")'),
("tutte le strategie usano il fondo",e,'if s not in PARCHEGGIANO or s in CHIUSE:','if False:'),
("l'ultimo prezzo non si salva",e,'noti[sim] = {"prezzo": prezzi[sim], "del": str(g.date())}','pass'),
("IEF senza prezzo ferma tutto",e,'            if serve(sim, parti, pos_f):\n                raise','            if sim != PARCHEGGIO:\n                raise'),
("IEF senza prezzo non ferma mai",e,'            if serve(sim, parti, pos_f):\n                raise','            if sim == "SPY":\n                raise'),
("avvia: il fondo blocca di nuovo lo SPY",a,'for sim in (s for s in E.SIMBOLI if s != E.PARCHEGGIO):','for sim in E.SIMBOLI:'),
("avvia: la prova d'installazione non guarda il fondo",a,'male += [fondo] if fondo else []','pass'),
]
def uno(k):
    i,(n,src,x,y)=k
    if x:
        if src.count(x)!=1: return f"NON APPLICATO ({src.count(x)}): {n}"
    d=B/f"m2_{i}"; shutil.rmtree(d,ignore_errors=True); shutil.copytree(base,d)
    if x: (d/("stock/demo2/esegui.py" if src is e else "stock/demo2/macchina/avvia.py")).write_text(src.replace(x,y))
    r=subprocess.run([sys.executable,"-m","pytest","stock/demo2","-q","-x" if x else "-q","-W","ignore","-p","no:cacheprovider","--no-header"]+(["--deselect",DES] if DES else []),cwd=d,capture_output=True,text=True)
    shutil.rmtree(d,ignore_errors=True)
    u=[z for z in r.stdout.strip().splitlines() if z.startswith("FAILED")][:3]
    return f"{'preso' if r.returncode==1 else 'PASSA' if r.returncode==0 else 'ERRORE '+r.stdout[-200:]}: {n} | {r.stdout.strip().splitlines()[-1][:60]} {[z[7:130].split('::')[-1] for z in u]}"
DES=None
print(uno((99,("nessun errore (copia pulita)",e,"","")))); sys.stdout.flush()
with ThreadPoolExecutor(4) as p:
    for z in p.map(uno,enumerate(M)): print(z,flush=True)
