# Prova 289: la tendenza della moneta contro il Bitcoin e contro il mercato, come filtro del funding

Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024. Regole `DUECENTOTTANTANOVESIMA.md` (commit 7a9f38f), verifica `verifica_duecentottantanovesima.md`.

### Riepilogo
* **Nessuna delle 4 varianti supera i cinque punti.** Secondo l'esame scritto prima: non promettenti.
* RT-B su G1 (contro il Bitcoin) è la migliore: +1.561% nel 2022-2024 contro +292% di G1 e +954% della tendenza assoluta; passa i punti 1, 2 e 4, non il 3
  (giorni in perdita più pesanti) e non il 5 (probabilità 0,77 sotto 0,80).
* Lettura scritta prima: G1 contro il Bitcoin = **della moneta** (quota 1,46); G1 contro il mercato (0,02), F5 contro il Bitcoin (0,09) e F5 contro il
  mercato (-0,39) = **clima di mercato**. Le quattro letture non si accordano tra loro.
* Cancello 0: nessuna variante è la tendenza assoluta con un altro nome (stati uguali 67%-81%).
* La tendenza relativa **non** tiene i lati più pieni: in media ha meno monete per lato della tendenza assoluta.

### La prova come è scritta (citata) e scala di tempo
* «RT-B: rapporto `C_moneta / C_Bitcoin` sopra o sotto la media dei suoi 20 giorni (Bitcoin e Ether: contro Ether e Bitcoin [...])».
* «RT-M: rapporto `C_moneta / indice` con l'indice del mercato a pesi uguali delle monete dell'universo del giorno».
* «Varianti: {RT-B, RT-M} × {G1, F5} = 4, nessuna scelta; finestra solo 20 giorni.»
* «Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro» (discesa sul 2021-2024, come chiuso prima del calcolo).
* Scala: G1 ogni giorno, F5 ogni lunedì; conto seguito ora per ora. G1 e F5 al 300% con lo stop del conto vero, costi e funding del motore ufficiale.

### Implementazione
`research/programma7/duecentottantanovesima.py` (importa dalle prove 257, 275 e 278 senza modificarle). Il programma **non è ancora committato**: il registro
riporta il commit delle regole (7a9f38f). Seme 0 (nessun sorteggio). Controlli: basi di G1 e F5 e tendenza assoluta di G1 e F5 rifanno le serie salvate
con differenza 0; `tests/test_vault.py` passa.

### Varianti provate
4 (`G1_RT-B`, `G1_RT-M`, `F5_RT-B`, `F5_RT-M`), nessun errore. Registro `research/trials/duecentottantanovesima.csv` (16 righe: 4 controlli,
4 riferimenti, 4 varianti, 4 sintesi). Serie in `risultati_duecentottantanovesima/`: `giorni_G1_RT-B.csv.gz`, `giorni_G1_RT-M.csv.gz`,
`giorni_F5_RT-B.csv.gz`, `giorni_F5_RT-M.csv.gz`; confronti `base_G1.csv.gz`, `base_F5.csv.gz`, `confronto_T1s_G1.csv.gz`, `confronto_T1s_F5.csv.gz`.
Misure complete in `tabella_varianti.json` ed `esame.json`.

### Risultati
| | G1 | G1 assoluta | G1 RT-B | G1 RT-M | F5 | F5 assoluta | F5 RT-B | F5 RT-M |
|---|---|---|---|---|---|---|---|---|
| composto 2022-2024 | +292% | +954% | +1.561% | +299% | +467% | +2.441% | +545% | +215% |
| composto 2021-2024 | +1.610% | +6.197% | +9.050% | +982% | +2.821% | +9.056% | +1.790% | +725% |
| l'anno 2022-2024 | +58% | +119% | +155% | +59% | +78% | +194% | +86% | +47% |
| l'anno 2021-2024 | +104% | +182% | +210% | +82% | +133% | +210% | +109% | +70% |
| Sharpe 2022-2024 | 1,46 | 1,91 | 1,77 | 1,07 | 1,83 | 2,43 | 1,41 | 0,96 |
| Sharpe 2021-2024 | 1,86 | 2,24 | 2,05 | 1,22 | 2,15 | 2,33 | 1,49 | 1,13 |
| discesa oraria 2021-2024 | -45,9% | -36,2% | -41,5% | -65,0% | -43,0% | -37,8% | -47,0% | -56,4% |
| 2021 | +336% | +498% | +451% | +171% | +415% | +260% | +193% | +162% |
| 2022 | +50% | +90% | +139% | +28% | +58% | +141% | +67% | +6% |
| 2023 | +7% | +62% | +59% | -36% | +50% | +191% | +75% | +17% |
| 2024 | +144% | +242% | +338% | +387% | +139% | +262% | +121% | +155% |
| anni positivi su 4 | 4 | 4 | 4 | 3 | 4 | 4 | 4 | 4 |
| somma giorni in perdita 2022-2024 (punti) | -647 | -809 | -927 | -1.068 | -638 | -812 | -965 | -1.066 |
| giorni sotto -4,5% (2021-2024 / 2022-2024) | 24 / 15 | 44 / 27 | 55 / 34 | 81 / 45 | 25 / 14 | 48 / 27 | 75 / 51 | 93 / 55 |
| monete comprate / vendute (media) | 25,2 / 26,6 | 18,2 / 20,6 | 14,7 / 18,8 | 11,3 / 17,7 | 24,6 / 24,6 | 17,9 / 19,2 | 14,6 / 17,0 | 11,1 / 16,3 |
| peso massimo di una moneta (massimo / media dei massimi, % del conto) | 66 / 14 | 88 / 23 | 80 / 26 | 76 / 26 | 66 / 15 | 77 / 24 | 72 / 27 | 68 / 27 |
| spese l'anno (% del conto) | 10 | 24 | 26 | 24 | 5 | 7 | 8 | 9 |
| stop scattati | 1 | 1 | 3 | 5 | 2 | 2 | 5 | 6 |

Cinque punti contro la base (1 guadagno e 2 anni su 3, 2 Sharpe, 3 giorni in perdita, 4 discesa, 5 esame e nessun anno negativo):

| variante | 1 | 2 | 3 | 4 | 5 | probabilità non sia fortuna | t robusto | quota del vantaggio | lettura |
|---|---|---|---|---|---|---|---|---|---|
| G1 RT-B | sì | sì | no | sì | no | 0,77 | 3,75 | 1,46 | della moneta |
| G1 RT-M | no | no | no | no | no | 0,19 | 2,14 | 0,02 | clima di mercato |
| F5 RT-B | sì | no | no | no | no | 0,39 | 2,96 | 0,09 | clima di mercato |
| F5 RT-M | no | no | no | no | no | 0,16 | 2,02 | -0,39 | clima di mercato |

Esame: mazzo di 735 serie, 245 famiglie.

Differenza settimana per settimana (media in punti a settimana, t con settimane efficaci), 2022-2024, e senza le 5 settimane migliori:

| | contro la base | senza le 5 | contro la tendenza assoluta | senza le 5 |
|---|---|---|---|---|
| G1 RT-B | +1,20 (t 2,68) | +0,51 (t 0,66) | +0,46 (t 1,17) | -0,08 (t -0,11) |
| G1 RT-M | +0,25 (t 0,59) | -0,44 (t -0,54) | -0,48 (t -1,21) | -1,04 (t -1,30) |
| F5 RT-B | +0,25 (t 0,57) | -0,36 (t -0,46) | -0,85 (t -2,07) | -1,30 (t -1,51) |
| F5 RT-M | -0,21 (t -0,44) | -0,82 (t -0,97) | -1,31 (t -2,86) | -1,78 (t -2,03) |

Per riferimento, la tendenza assoluta contro la base: G1 +0,74 (t 2,28), senza le 5 +0,20 (t 0,32); F5 +1,10 (t 2,13), senza le 5 +0,25 (t 0,38).

Bitcoin sopra o sotto la media dei 50 giorni, rendimento medio al giorno (descrittivo):

| | 2021-2024 sopra (790 giorni) | sotto (666) | 2022-2024 sopra (575) | sotto (519) |
|---|---|---|---|---|
| G1 | 0,17% | 0,28% | 0,08% | 0,21% |
| G1 assoluta | 0,30% | 0,35% | 0,21% | 0,29% |
| G1 RT-B | 0,31% | 0,43% | 0,21% | 0,41% |
| G1 RT-M | 0,22% | 0,22% | 0,09% | 0,27% |
| F5 | 0,27% | 0,25% | 0,17% | 0,18% |
| F5 assoluta | 0,31% | 0,41% | 0,27% | 0,39% |
| F5 RT-B | 0,26% | 0,26% | 0,22% | 0,20% |
| F5 RT-M | 0,23% | 0,18% | 0,12% | 0,18% |

Cancello 0 (quota di monete con lo stesso stato della tendenza assoluta, sole calcolabili): G1 RT-B 80%, G1 RT-M 68%, F5 RT-B 81%, F5 RT-M 67%.
Giorni-lato o settimane-lato in cui la regola dei 5 ha spento il filtro (comprate / vendute): G1 RT-B 301 / 149, G1 RT-M 100 / 37, F5 RT-B 40 / 21, F5 RT-M 12 / 7.

### Variante migliore e sensibilità
G1 RT-B. Non ci sono varianti vicine (una sola finestra, 20 giorni). La stessa misura su F5 dà un risultato molto più debole, e l'altra misura relativa
(contro il mercato) su G1 non dà vantaggio.

### Anomalie e possibili errori
Nessun errore di motore o di dati trovato. Da notare: con la tendenza relativa i lati sono più stretti, gli stop più frequenti (3-6 contro 1-2) e il giorno
peggiore per somma delle perdite più pesante.

### Varianti non previste che proporrei
Nessuna.

### Domande aperte
Nessuna sulle regole. La sessione principale deve aggiungere le 4 serie in `research/programma6/asticella.py` e la riga nel registro, e committare il programma.

### Letture delle regole scelte
Oltre ai punti 1-17 della verifica, accettati prima del calcolo:
* «settimane migliori tolte» contro la tendenza assoluta: tolte le 5 con la differenza più alta contro di lei (non contro la base);
* monete per lato e peso massimo: sui pesi decisi, in tutti i giorni (G1) o lunedì (F5) del 2021-2024, anche quelli con il conto fermo dopo uno stop;
* «annuo» passato all'esame: il rendimento composto del periodo, come nella prova 275 (conta il segno).
