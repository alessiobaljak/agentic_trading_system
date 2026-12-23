# Prova 154: esito NON interessante (23 dicembre 2026). La lettura fissata fallisce: V1 non batte lo SPY e V3 perde. Il periodo chiuso non si apre
**Cosa può sbagliare:** fondi scelti fra quelli vivi oggi; prestabilità di oggi (un corto su tre tolto); quote registrate in ritardo da alcuni fondi; file del fornitore di oggi, non confrontato con copie di allora (nessuna trovata).
Ogni cella: 2017-2024 (decide) / 2016-2024. Sharpe, t e probabilità sono oltre i contanti. Spese = costi + debito + prestito. Operazioni: mensili (V5 settimanali); giorni 2012 / 2264.
| Variante | Rendimento annuo conto | Discesa peggiore | Sharpe | t robusto (con tetto ai giorni) | Prob. battere SPY (con tetto) | Spese l'anno | Anni non positivi | Criterio tuo / esame |
|---|---|---|---|---|---|---|---|---|
| SPY tenuto | 14,7% / 14,4% | -33,7% | 0,72 / 0,73 | | | | | |
| **V1** SSO+lunghi-corti | 10,3% / 10,1% | -32,9% | 0,50 / 0,51 | 1,51 (1,41) / 1,66 (1,52) | 0,25 (0,27) / 0,23 (0,25) | 2,5% | 2018, 2022 | no / no |
| V2 SPY a debito | 8,9% / 8,7% | -34,0% | 0,43 / 0,43 | 1,34 (1,21) / 1,45 (1,29) | 0,18 (0,20) / 0,15 (0,18) | 5,9% | 2018, 2022 | no / no |
| V3 solo coppia | -3,7% / -3,8% (contanti 2,2% / 2,0%) | -39,2% / -42,5% | -0,52 / -0,46 | -1,42 / -1,36 | 0,00 / 0,00 | 5,0% | 6 anni su 8 / 7 su 9 | no / no |
| V4 senza corti | 12,4% / 13,0% | -37,3% | 0,59 / 0,64 | 1,79 (1,68) / 2,07 (1,93) | 0,35 (0,36) / 0,39 (0,39) | 0,5% | 2018, 2022 | no / no |
| V5 settimanale | 5,8% / 4,9% | -32,7% | 0,27 / 0,24 | 0,87 (0,78) / 0,82 (0,73) | 0,08 (0,10) / 0,05 (0,07) | 5,5% | 2018, 2022 (e 2016) | no / no |
| V6 flusso vecchio | 6,8% / 7,3% | -38,2% | 0,32 / 0,36 | 0,94 (0,91) / 1,12 (1,08) | 0,13 (0,13) / 0,13 (0,13) | 2,5% | 2018, 2022 | no / no |
**Lettura punto per punto (2017-2024):** (1) criterio su V1: **no** (10,3% contro 14,7%; discesa pari, -32,9% contro -33,7%); (2) V3 sopra i contanti: **no** (-3,7% contro 2,2%); (3) V1 rende più di V6: sì. Ne servono tre: non va al revisore.
**Per anno 2016→2024 (%):** V1 8,8 18,7 -12,0 32,9 15,1 19,5 -22,3 19,2 23,4 · V3 -4,8 -3,1 -11,3 5,9 0,4 -13,5 -4,9 -5,3 4,5 · SPY 12,0 21,7 -4,6 31,2 18,3 28,7 -18,2 26,2 24,9.
**Lati, senza spese (2017-2024 / 2016-2024):** riscatti 10,9 / 12,5% l'anno; creazioni prestabili 9,1 / 10,4%; tutti gli ammessi 9,7 / 10,4%; SPY 14,7 / 14,4%. Il verso è quello dello studio ma piccolo: coppia +0,15% al mese (t 0,5); senza spese V3 rende +1,3% l'anno, le spese ne mangiano 5.
**Caso (1.000 sorteggi, seme 154):** V1 batte l'81% / 83% dei sorteggi (mediana a caso 9,0% / 8,7%, 95° posto 11,3%): non si distingue dal caso. **SPY:** beta di V1 0,98, correlazione 0,95 (nei giorni sotto -2%: V1 -3,07%, SPY -3,15%); V3 beta 0,04.
**Accanto:** V1 ordine alla chiusura del giorno dopo 10,7% / 10,3%; con 0,02% sui fondi 10,8% / 10,7%. Corti non prestabili: 32% / 33% delle scelte, mai un mese senza corti (mediana 6). Ammessi 28-46 (mediana 41).
**2007-2015** (pochi fondi: ammessi 0-29, coppia in 102 mesi su 108): V1 1,9%, V3 -4,4%, V4 3,1%, SPY 6,3%; riscatti 0,7% contro creazioni -0,3% senza spese: neanche nel campione degli autori paga.
**Aggiunto dopo aver visto i numeri** (`accanto.py`, solo informazione): debito compensato dal ricavato dei corti (2017-2024): V1 10,3%, V2 12,7%, V3 -3,5%, V5 5,8%, V6 6,9% (lettura invariata); in `prova.py` solo il parametro `compensa`, spento per le varianti.
**Problema grave:** la leva di notte supera 2 volte per scivolamento dentro il mese (le regole la limitano): V3 fino a 2,51, V2 2,17; V1 contando SSO doppio fino a 2,22 (oltre 2 in 1375 giorni su 2264, parte di poco). Letto come limite agli ordini (punto 13); margine mai violato. Un demo dovrebbe tenere un cuscinetto.
**Dati:** due correzioni prima di ogni rendimento (SPLG ora SPYM; XLF 2016 era uno scorporo, non un frazionamento). Controlli in `VERIFICA.md`, 21 letture in `AMBIGUITA.md`, 6 varianti × 2 periodi in `varianti.csv`, 4 prove automatiche passano; storia di git non aperta (i salvataggi delle regole non li ho verificati).
