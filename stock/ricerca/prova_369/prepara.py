"""Prova 369: costruisce i due blocchi (azioni e fondi) in un processo a parte, per la memoria, e li scrive in dati/p369/tmp/.
Uso: python3 prepara.py            (dati veri: blocco_S.pkl e blocco_F.pkl)
     python3 prepara.py 2019-01-01 (prezzi e SPY guastati da quella data: alterato_S.pkl e alterato_F.pkl)"""
import pickle, resource, sys
import mattoni as MT

TMP = MT.D + "p369/tmp/"

if __name__ == "__main__":
    altera = sys.argv[1] if len(sys.argv) > 1 else None
    MT.GUASTO_SPY = altera
    nome = "alterato" if altera else "blocco"
    for lettera, fa in (("F", MT.blocco_F), ("S", MT.blocco_S)):
        pickle.dump(fa(altera), open(TMP + nome + "_" + lettera + ".pkl", "wb"), protocol=4)
    print("preparato; memoria massima", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2), "GB", flush=True)
