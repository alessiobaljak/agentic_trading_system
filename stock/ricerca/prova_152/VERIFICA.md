# Prova 152: controlli (22 dicembre 2026). Fatti da chi calcola la prova: non è la revisione.

## Prima del calcolo
* V3 della 151 rifatta con il codice importato: **identica** (2.245 giorni, 3.186 operazioni, scarto massimo 1e-16; `risultati/controllo_151.txt`).
* Regole committate: detto dall'incarico; non controllato con git (la storia di git è chiusa all'area; un primo comando `git log` è stato bloccato).
* Letture chiuse in `AMBIGUITA.md` prima di qualsiasi rendimento della 152.

## Dopo il calcolo: `verifiche_prova152.py`, 16 su 16 (`risultati/verifiche.txt`)
* Motore su barre finte a mano (ultimo prezzo, finestra 9:35-10:04, margine, posti, costi, V4).
* **Sguardo avanti**: alterando a caso le barre dalle 9:35 il limite non cambia; moltiplicando per 10 i massimi prima delle 9:35 l'esecuzione non cambia.
* V1 riscritta in altro modo: serie uguale (scarto sotto 1e-12). Modulo rifatto dai file della SEC: uguale a quello della 151 su tutti gli eventi.
* Barre riscaricate contro quelle della 151: 485.712 confrontate, 100% uguali.
* 25 operazioni a caso più tutte quelle con rendimento oltre il 25% (6) rifatte scaricando di nuovo: 30 su 31 uguali; l'altra (SIVBQ 9/3/2023) torna
  chiedendo senza `asof` (vedi `RISULTATI.md`). Le estreme: `risultati/operazioni_estreme.csv`.
* Nessuna data dopo il 31/12/2024.
