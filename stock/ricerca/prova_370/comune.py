"""Prova 370: impostazioni comuni. Va importato PRIMA di numpy e torch.
Processori: 1 (il numero si cambia solo con PROCESSORI qui sotto o con l'argomento di rete.py); memoria: mai oltre 2,5 GB."""
import os, resource, sys

PROCESSORI = 1
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "ARROW_NUM_THREADS"):
    os.environ[_v] = str(PROCESSORI)
MEMORIA = int(2.5 * 2**30)


def limita():
    resource.setrlimit(resource.RLIMIT_DATA, (MEMORIA, resource.getrlimit(resource.RLIMIT_DATA)[1]))


def memoria_massima():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2)


limita()
RADICE = "/home/user/agentic_trading_system"
D = RADICE + "/stock/ricerca/dati/"
P = D + "p370/"
QUI = RADICE + "/stock/ricerca/prova_370/"
sys.path.insert(0, RADICE)
