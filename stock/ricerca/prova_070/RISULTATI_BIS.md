# Prova 70 bis: accordi per contanti accanto allo SPY (25/12/2026, solo 4/1/2016 - 31/12/2024)
**Esito: non passa.** La versione fissata V0 rende 12,5% l'anno contro il 14,4% dello SPY (discesa 32,3% contro 33,7%). Rimescolati non eseguiti (servono le condizioni 1-4). Periodo chiuso non aperto.

| Versione | Guadagno l'anno (SPY 14,4%) | Discesa (SPY -33,7%) | Sharpe oltre i contanti (SPY 0,73) | Parte accordi l'anno | Accordi comprati | Con spese 0,15% |
|---|---|---|---|---|---|---|
| **V0** SPY 80% + sopra 10% | 12,5% | -32,3% | 0,69 | +0,99 | 65 | 12,5% |
| V1 senza soglia | 11,5% | -35,4% | 0,59 | +0,37 | 304 | 11,3% |
| V2 soglia 20% | 12,4% | -31,9% | 0,70 | +0,70 | 28 | 12,4% |
| V3 solo accordi | 2,7% | -5,7% | 0,23 | +1,16 | 65 | 2,7% |

**Lettura di V0**
1. Più dello SPY con discesa non superiore: **no** (-1,9 punti l'anno).
2. Parte accordi netta positiva in 7 anni su 9 (persi 2017 e 2024); senza 2020 +7,9%, senza 2021 +6,1% (somme): **sì**.
3. t robusto di V0 meno SPY almeno 2: **no** (-1,70).
4. Battere lo SPY con lo sconto almeno 0,80: **no** (0,44 sullo Sharpe; 0,02 sulla differenza con sconto; lettura più dura 0,09).
Esame intero: non passa (2018 e 2022 non positivi, t 2,35; probabilità con sconto, contro zero, 0,84).

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V0 | 10,7 | 16,1 | -1,3 | 26,0 | 14,9 | 25,8 | -12,8 | 21,8 | 17,5 |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| parte accordi V0 | 1,0 | -0,7 | 2,3 | 1,3 | 1,0 | 2,8 | 2,5 | 0,8 | -2,1 |

**Da riportare comunque**
* Eventi 2.260; con simbolo 2.016; con prezzi validi 1.377 (60,9%, soglia 60%: per un soffio); con offerta letta 482; ammessi ai filtri 385; comprati V0 65, V1 304. Per anno (trovati / simbolo / prezzi / offerta / V0): `risultati_bis/conteggi_per_anno.csv` (V0 da 3 nel 2020 a 11 nel 2023).
* Persi: nessun importo nella fascia 560, con azioni 335, controllo (d) 201, sotto 3 $ 187, senza simbolo 244, senza prezzo a D 130, altri 126; poi 97 ai filtri di D+1.
* V0: 3,6 accordi aperti in media (massimo 9), 18% del conto sugli accordi (massimo 45%), debito medio 2,8% (nel 40% dei giorni). Guadagno medio per accordo +2,7% lordo (+2,6% netto, mediano +4,1%) in 127 sedute; perdita finale oltre 15%: 6 (16 di passaggio).
* Uscite V0: 33 usciti dalla borsa (+6,8% medio), **32 ancora quotati dopo 180 sedute (-1,5%)**: metà di quello che compra non si chiude.
* Febbraio-aprile 2020: discesa -32,3% (SPY -33,7%), rendimento del periodo -10,4% (SPY -9,2%), parte accordi -2,8%.
* Debito: V0 non pareggia lo SPY nemmeno a tasso zero (-1,7 punti). Correlazione parte accordi e SPY 0,51. Al netto anche degli interessi persi sui contanti: +0,69 l'anno.
* Controllo dei 30 documenti: **27 su 30** (25 contando come errati i 2 accordi misti), passa. Errori: una liquidazione, una proposta di un terzo, un riacquisto di azioni proprie. Riletti da me, non da una persona.

**Cosa può sbagliare**
* La scelta per scarto largo **pesca gli errori di lettura**: in 30 accordi V0 a caso 4 importi sono sbagliati (compratore invece di comprata, valore di azioni) e 3 sono scelte contanti o azioni (`controllo_30_v0.csv`; solo informazione). La fonte pulita non è stata misurata.
* La regola scritta perde molti accordi in contanti veri («$26.00 in cash» senza «per share» vicino): 109 dei 560 senza importo hanno «$X in cash» nella fascia.
* Il controllo (d), invariato dalla 70, guarda i prezzi dopo l'evento (201 scartati): può togliere accordi in modo non casuale.
* Ingresso al primo prezzo della barra, non all'asta (trappola 67). Pochi accordi (65): la misura è debole.
* Proposte **non eseguite** (prova nuova, da scrivere prima): accettare anche «$X in cash»; scartare chi compra (controllo sul nome della società comprata) e le scelte contanti o azioni; uscire se l'accordo viene rotto.

Letture scelte: `AMBIGUITA_BIS.md`. Codice `bis_dati.py`, `bis_testi.py`, `bis_prova.py`, test `bis_test.py`; uscite in `risultati_bis/`.
