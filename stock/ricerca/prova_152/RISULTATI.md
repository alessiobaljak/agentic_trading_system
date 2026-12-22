# Prova 152: vendere allo scoperto con un ordine limite i crolli d'apertura con una notizia ufficiale (22 dicembre 2026)

## Riepilogo
**La regola fissata (V1) non passa né l'esame né il criterio del proprietario. Il periodo chiuso (dal 2/1/2025) non si apre.**
* V1 rende il 18,4% l'anno contro il 15,2% dello SPY, ma la discesa peggiore è −35,3% contro −33,7%: il criterio del proprietario cade sulla discesa.
* L'esame cade: 2018 e 2022 negativi, t robusto 2,89 (2,64 contando solo i giorni veri), probabilità di battere lo SPY 0,64 (servono 0,80).
* **Il limite viene eseguito soprattutto sui casi meno buoni.** È eseguito il 93,9% degli ordini, con un lordo di 10 punti base. Il 6% non eseguito avrebbe reso
  352 punti base: sono i titoli che scendono subito. Contro l'entrata a mercato della 151 (lordo 27,7) si risparmia sul costo ma si perde di più.
* **Il numero dipende da quanto si è generosi sull'esecuzione**: margine 1,000 → 21,8% l'anno; 1,0005 (regola) → 18,4%; 1,0015 → 12,3%.
* Senza i 10 giorni migliori V1 fa 13,8%, sotto lo SPY (15,2%).

## La prova come è scritta, e scala di tempo
Regole: `REGOLE.md`. «Alle 9:35: ordine limite di vendita allo scoperto a L = ultimo prezzo prima delle 9:35 più 1 centesimo, valido fino alle 10:05.
**Eseguito solo se** il massimo di una barra al minuto fra le 9:35 e le 10:04 arriva almeno a L × 1,0005 [...]; prezzo d'esecuzione L. [...] Uscita:
asta di chiusura. Niente corti la notte.» Versione fissata: **V1**. Scala: in giornata. Sviluppo 1/2/2016-31/12/2024, 2.245 giorni.

## Implementazione
`controllo_151.py` (la V3 della 151 torna identica: scarto 1e-16), `scarica.py` (barre al minuto complete, con il massimo), `prova.py`,
`verifiche_prova152.py`. Il codice della 151 è importato e non modificato. Seme 152. Non committato; la storia di git non è stata aperta.
Letture: `AMBIGUITA.md`, chiuse prima di ogni rendimento. Controlli: `VERIFICA.md`.

## Varianti provate
Le 6 delle regole più gli «accanto»: **26 righe** in `varianti.csv` (6 varianti; margine 1,000 e 1,0015 e prestito 20% per ognuna delle 6; V1 con
ordine alle 9:31 e alle 9:40). Le ultime due **non sono previste dalle regole**: dichiarate in `AMBIGUITA.md` punto 16 prima del calcolo (trappola 45).

## Risultati
Conto = SPY sempre al 100% più i corti. SPY negli stessi giorni: **15,20% l'anno, discesa −33,7%, Sharpe oltre i contanti 0,77**.

| V | ordini / eseguiti | quota eseguiti | annuo sul conto | discesa | Sharpe oltre contanti | t robusto (con tetto) | prob. non fortuna | prob. battere SPY | anni negativi | lordo / costo / netto per operazione (punti base) | costi l'anno | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V1** (fissata) | 3.243 / 3.044 | 93,9% | 18,36% | −35,3% | 0,89 | 2,89 (2,64) | 0,998 | 0,64 | 2018, 2022 | 9,8 / 1,3 / 8,5 | 0,45% | no | **no** |
| V2 risultati trimestrali | 2.712 / 2.540 | 93,7% | 18,86% | −35,7% | 0,91 | 2,84 (2,72) | 0,997 | 0,66 | 2018, 2022 | 12,9 / 1,3 / 11,6 | 0,38% | no | no |
| V3 altri moduli | 557 / 528 | 94,8% | 14,41% | −31,6% | 0,74 | 2,56 (2,19) | 0,994 | 0,45 | 2018, 2022 | −10,5 / 1,3 / −11,8 | 0,08% | no | no |
| V4 con SPY comprato | 3.243 / 3.044 | 93,9% | 15,97% | −40,5% | 0,75 | 2,42 (2,23) | 0,991 | 0,46 | 2018, 2022 | 9,8 / 1,3 / 8,5 (più la parte SPY) | 0,45% | no | no |
| V5 5% per titolo | 3.328 / 3.121 | 93,8% | 17,14% | −32,0% | 0,88 | 2,93 (2,64) | 0,998 | 0,64 | 2018, 2022 | 10,4 / 1,3 / 9,1 | 0,23% | no | sì |
| V6 controllo (senza modulo) | 3.792 / 3.613 | 95,3% | 0,83% | −48,1% | 0,05 | 0,18 (0,16) | 0,57 | 0,01 | 2018, 2020, 2022 | −29,8 / 1,3 / −31,1 | 0,53% | no | no |

La «probabilità di non fortuna» alta di V1-V5 riguarda il conto, che è per gran parte SPY: il confronto che conta è «prob. battere SPY».

Conto per anno (%), 2016 da febbraio:
| V | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | beta |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | 17,9 | 21,7 | −4,6 | 31,2 | 18,3 | 28,7 | −18,2 | 26,2 | 24,9 | 1,00 |
| V1 | 34,8 | 39,6 | −8,4 | 14,9 | 11,8 | 22,7 | −15,9 | 36,4 | 44,2 | 0,86 |
| V2 | 33,9 | 38,9 | −7,2 | 19,5 | 17,4 | 27,3 | −22,1 | 28,7 | 50,8 | 0,91 |
| V3 | 19,8 | 22,3 | −5,8 | 26,2 | 10,3 | 24,3 | −13,1 | 33,7 | 19,4 | 0,95 |
| V4 | 32,3 | 40,0 | −10,0 | 14,5 | 1,6 | 23,0 | −14,2 | 34,6 | 35,9 | 0,96 |
| V5 | 26,7 | 30,4 | −7,2 | 22,9 | 17,2 | 26,1 | −17,1 | 30,8 | 35,7 | 0,92 |
| V6 | 6,7 | 16,9 | −22,5 | 28,4 | −32,5 | 45,1 | −35,5 | 16,0 | 18,4 | 0,79 |

### Misure accanto (non giudicano)
| V | margine 1,000: annuo / discesa | margine 1,0015: annuo / discesa | prestito 20%: annuo / discesa | 2016-2022: annuo (SPY 12,4%) / discesa | 2023-2024: annuo (SPY 25,6%) / discesa | senza i 10 giorni migliori: annuo / discesa |
|---|---|---|---|---|---|---|
| V1 | 21,8% / −32,1% | 12,3% / −39,0% | 16,5% / −37,0% | 12,7% / −35,3% | 40,4% / −6,8% | 13,8% / −37,8% |
| V2 | 21,7% / −35,7% | 14,0% / −36,9% | 17,3% / −35,9% | 13,5% / −35,7% | 39,5% / −6,7% | 14,9% / −35,7% |
| V3 | 14,9% / −31,1% | 13,1% / −31,6% | 14,1% / −31,8% | 11,1% / −31,6% | 26,5% / −9,8% | 10,8% / −36,0% |
| V4 | 19,3% / −37,7% | 10,2% / −43,8% | 14,1% / −42,0% | 10,9% / −40,5% | 35,4% / −9,5% | 12,2% / −40,5% |
| V5 | 18,8% / −31,8% | 14,0% / −32,0% | 16,2% / −32,2% | 12,8% / −32,0% | 33,4% / −7,3% | 14,5% / −35,5% |
| V6 | 2,9% / −42,1% | −1,6% / −54,5% | −1,1% / −54,2% | −3,5% / −42,0% | 17,3% / −13,4% | −5,4% / −70,5% |

SPY senza confronto di periodo: discesa −33,7% nel 2016-2022 e −10,0% nel 2023-2024.

**Eseguiti contro non eseguiti** (lordo del corto da L alla chiusura, punti base; per i non eseguiti è un prezzo mai ottenuto):
V1 10 contro 352; V2 13 contro 354; V3 −10 contro 330; V5 10 contro 361; V6 −30 contro 324.

**Salti sotto e sopra −10%** (netto per operazione; somma annua sul conto):
| V | ≤ −10%: ordini, eseguiti, netto, somma | > −10%: ordini, eseguiti, netto, somma |
|---|---|---|
| V1 | 742, 93,1%, 33,3, 2,6% | 2.501, 94,1%, 1,2, 0,3% |
| V2 | 653, 92,5%, 22,3, 1,5% | 2.059, 94,0%, 8,2, 1,8% |
| V3 | 96, 97,9%, 56,9, 0,6% | 461, 94,1%, −26,7, −1,3% |
| V5 | 762, 93,0%, 26,4, 1,0% | 2.566, 94,0%, 4,0, 0,5% |
| V6 | 316, 93,4%, −57,2, −1,9% | 3.476, 95,5%, −28,7, −10,7% |

**Ora dell'ordine, V1** (non prevista dalle regole): 9:31 → 16,45%, discesa −35,2%, prob. SPY 0,49, criterio no; 9:35 → 18,36%, −35,3%, 0,64, no;
9:40 → 19,43%, −31,8%, 0,72, criterio sì. Il criterio cambia esito con 5 minuti di differenza.

## Variante migliore e sensibilità
Per rendimento la migliore è la V2 (18,9%), a ridosso di V1; nessuna passa l'esame. Solo la V5 supera il criterio del proprietario (17,1%, discesa
−32,0%), ma non è la versione fissata, ha t 2,93 e probabilità 0,64, e con margine 1,0015 scende a 14,0%, sotto lo SPY. Non si apre niente per lei.

### Cosa regge e cosa no
* Regge: con la notizia ufficiale il corto va molto meglio che senza (V1 +8,5 punti base netti contro −31,1 della V6).
* Non regge: che l'ordine limite conservi il guadagno. Si risparmiano circa 12 punti base di costo, ma il lordo medio passa da 27,7 (151, a mercato,
  insieme di eventi quasi uguale) a 9,8.

## Anomalie e possibili errori di dati o motore
* Nessun errore trovato nel motore. Le barre al minuto della 151 non avevano il massimo: riscaricate (485.712 barre confrontate, tutte uguali).
* 1 operazione su 31 non «rifatta» da Alpaca: SIVBQ 9/3/2023. La richiesta di controllo usava `asof` e tornava vuota; la prova usa la serie senza
  `asof`, che ricontrollata a mano torna (L 165,513, massimo 177,75, chiusura 106,04). Verifica lasciata com'era.
* 807 ordini di V1 hanno il prezzo già a −10% (regola 201). L'ultimo scambio + 0,01 $ può stare sotto la miglior offerta di acquisto di quel momento:
  la borsa allora sposterebbe il prezzo più su. Non controllato (servono le quotazioni).
* Il massimo al minuto non dice se l'ordine, in coda al prezzo L, sarebbe stato davvero eseguito: la sensibilità al margine è forte.
* L'uscita è la chiusura giornaliera di Alpaca, che non è sempre il prezzo d'asta ufficiale (trappola 43). Prestabilità non controllata.
* Eventi con modulo: 3.365; senza serie al minuto 11; senza prezzo prima delle 9:35 14; 1 ordine senza barre nella finestra.

## Correzioni dopo aver visto i numeri
**Nessuna** su regole, codice o dati. (Corretta solo, prima di ogni calcolo, una riga della prova finta nelle verifiche.) Le correzioni dei salti falsi
ereditate dalla 151 erano state fatte là dopo aver visto i rendimenti della 151.

## Varianti non previste che proporrei (non eseguite)
Nessuna sullo sviluppo: è già visto e un ritocco del limite o dell'ora sceglierebbe il numero più bello.

## Domande aperte
1. Le regole dicono «nessuno scarico nuovo, salvo minuti mancanti»: ho riscaricato le barre al minuto perché mancava il massimo. Va bene questa lettura?
2. La strada si chiude qui, come dicono le regole (V1 non passa il criterio)?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (16 punti). Le principali: prezzo ≥ 10 $ sulla chiusura prima non rettificata; ultimo prezzo = chiusura dell'ultima barra
9:30-9:34, senza la quale non c'è ordine; i posti vanno solo agli ordini che si possono mettere; L non arrotondato; costo di SPY in V4 0,02% in entrata.
