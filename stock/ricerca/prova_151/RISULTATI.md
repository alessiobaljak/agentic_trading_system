# Prova 151: comprare i crolli d'apertura senza una notizia ufficiale (22 dicembre 2026)

## Riepilogo
**La regola fissata (V1, l'idea del video) non passa.** Rende il 14,2% l'anno contro il 15,2% dello SPY, con una discesa del 50% contro il 34%.
Il periodo chiuso (dal 2025) **non è stato aperto**. Nessuna delle 6 varianti passa l'esame.
* Il motivo del crollo conta davvero: senza modulo si guadagna poco (+3 punti base netti a operazione), con il modulo si perde comprando. «Comprare
  tutti i crolli» (V2, la regola del video) perde il 6% l'anno.
* La variante migliore è la **V3** (vendere allo scoperto i crolli **con** notizia): 20,8% l'anno, supera il criterio del proprietario ma **non**
  l'esame. Vedi «cosa può sbagliare».

### Cosa può sbagliare (prima di credere alla V3)
* Non era la versione fissata: è la migliore di 6, scelta dopo aver visto i numeri.
* Il criterio sulla discesa passa per un soffio: −33,66% contro −33,72% dello SPY. Con entrata alle 9:31 (−38,3%) o alla riapertura (−34,7%) non passa.
* Il t di 3,19 supera 3 solo perché l'esame conta più giorni efficaci (2.668) dei giorni veri (2.245); con il tetto è **2,93**.
* 706 vendite su 3.186 sono su titoli che aprono sotto di 10% o più: lì la legge americana (regola 201 della SEC) vieta di vendere allo scoperto al
  prezzo di chi compra. [Probabile: da verificare sul conto demo.] Rendono 47 punti base netti contro 5 delle altre; senza di loro il conto fa 16,6%.
* La prestabilità dei titoli non è controllata (manca lo storico); il prestito è il 3% fisso.

## La prova come è scritta
Regole: `REGOLE.md`. «Conto sempre al 100% in SPY. Nei giorni di evento, ogni titolo comprato all'apertura della barra delle 9:35 per il 10% del conto,
al massimo 10 titoli insieme [...], venduto all'asta di chiusura dello stesso giorno.» Versione fissata: V1. Scala: in giornata (9:35-chiusura).
Sviluppo: 1/2/2016 - 31/12/2024, 2.245 giorni.

## Implementazione
`scarica.py`, `lega.py`, `classifica.py`, `controlli.py`, `controllo_ora.py`, `misura_scarto.py`, `prova.py`, `controllo_grandi.py`, `falsi.py`,
`accanto.py`, `verifiche_prova151.py`. Seme 151. Non committato. Letture: `AMBIGUITA.md` (chiuse prima dei rendimenti). Dati: `VERIFICA.md`.

## Varianti provate
6, tutte registrate in `varianti.csv` (12 righe: 6 prima e 6 dopo la correzione dei salti falsi). V1 senza modulo comprato; V2 tutti comprati;
V3 con modulo venduto; V4 V1 più salti ≥ +4% senza modulo venduti; V5 V1 con salto ≤ −8%; V6 V2 sui 16 titoli del video.

## Risultati (dopo la correzione)
| V | operazioni | annuo sul conto | discesa | Sharpe oltre contanti | t robusto (con tetto) | prob. non fortuna | prob. battere SPY | anni non positivi (somma / composto oltre contanti) | lordo / costo / netto per operazione (punti base) | costi l'anno sul conto | esame | criterio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | - | 15,20% | −33,7% | 0,77 | - | - | - | - | - | - | - | - |
| V1 | 4.004 | 14,17% | −50,4% | 0,55 | 1,91 (1,63) | 0,97 | 0,22 | 2021, 2022 / 2021, 2022 | 15,4 / 12,4 / 3,1 | 5,6% | no | no |
| V2 | 6.773 | −6,16% | −74,6% | −0,11 | −0,35 (−0,31) | 0,36 | 0,00 | 2018, 21, 22, 23, 24 | −10,2 / 12,3 / −22,5 | 9,3% | no | no |
| V3 | 3.186 | 20,84% | −33,7% | 0,98 | 3,19 (2,93) | 1,00 | 0,74 | 2022 / 2018, 2022 | 27,5 / 13,4 / 14,1 | 4,8% | no | sì |
| V4 | 8.134 | 15,58% | −42,9% | 0,58 | 1,94 (1,74) | 0,97 | 0,27 | 2022 / 2020, 2022 | 15,8 / 12,7 / 3,1 | 11,6% | no | no |
| V5 | 747 | 19,50% | −34,9% | 0,84 | 2,89 (2,51) | 1,00 | 0,59 | 2018, 2022 / 2018, 2022 | 65,4 / 12,8 / 52,6 | 1,1% | no | no |
| V6 | 368 | 16,91% | −35,9% | 0,81 | 2,78 (2,43) | 1,00 | 0,55 | 2022 / 2022 | 48,3 / 7,3 / 41,0 | 0,3% | no | no |

Conto per anno (%):
| V | 2016* | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | beta |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | 17,9 | 21,7 | −4,6 | 31,2 | 18,3 | 28,7 | −18,2 | 26,2 | 24,9 | 1,00 |
| V1 | 27,8 | 22,1 | 5,2 | 23,3 | 80,0 | −14,2 | −27,8 | 25,8 | 14,7 | 1,22 |
| V2 | 1,2 | 1,4 | −11,7 | 27,6 | 59,0 | −26,1 | −46,5 | −5,6 | −17,1 | 1,33 |
| V3 | 42,2 | 42,1 | 0,7 | 18,7 | 8,7 | 21,7 | −19,2 | 41,3 | 47,9 | 0,85 |
| V4 | 26,2 | 25,9 | 12,5 | 25,9 | −0,8 | 13,4 | −21,5 | 28,6 | 42,2 | 0,93 |
| V5 | 19,9 | 26,6 | −0,6 | 26,2 | 32,8 | 23,8 | −3,8 | 24,8 | 30,0 | 1,05 |
| V6 | 16,4 | 18,7 | 2,8 | 29,5 | 13,7 | 38,1 | −15,9 | 27,2 | 30,2 | 1,04 |
\* dal 1° febbraio.

## Misure accanto (non giudicano)
**Per evento** (tutti gli eventi, senza il tetto di 10; punti base):
| V | eventi | lordo | netto | netto coperto con SPY | positivi (netti) |
|---|---|---|---|---|---|
| V1 | 7.890 | 34,5 | 20,6 | 31,3 | 51% |
| V2 | 11.436 | 16,5 | 3,0 | 11,7 | 49% |
| V3 | 3.261 | 27,7 | 14,2 | 10,5 | 53% |
| V4 | 16.426 | 4,4 | −10,0 | 9,5 | 49% |
| V5 | 1.048 | 40,8 | 27,0 | 63,7 | 52% |
| V6 | 379 | 45,7 | 38,4 | 41,3 | 47% |

* V1 netto per evento: 2016-2022 12,7 punti base, 2023-2024 65,4. Per anno: 2016 −39, 2017 +4, 2018 +87, 2019 −24, 2020 −60, 2021 +86, 2022 +90,
  2023 +1, 2024 +102. SPY che apre sotto −2% (2.724 eventi): −30; altri giorni: +47. V3 negli stessi giorni: −72 e +20. Tutti i dettagli (anni, lunghi e
  corti, tutte le entrate): `risultati/accanto_per_evento.csv`.
* Il tetto di 10 pesa molto: il netto di V1 scende da 21 a 3 punti base sulle operazioni davvero fatte.
* **Ora d'entrata** (conto, % l'anno): 

| V | 9:31 | 9:35 (regola) | 10:00 | alla riapertura se sospeso |
|---|---|---|---|---|
| V1 | 21,7 | 14,2 | 7,2 | 14,0 |
| V2 | −1,1 | −6,2 | −7,1 | −6,3 |
| V3 | 19,5 | 20,8 | 19,4 | 20,7 |
| V4 | 26,5 | 15,6 | 1,5 | 15,2 |
| V5 | 22,9 | 19,5 | 11,8 | 19,2 |
| V6 | 18,6 | 16,9 | 13,6 | 16,6 |

  Il risultato dei compratori dipende dai primi minuti: non è un vantaggio solido.
* **2016-2022 / 2023-2024** (conto, % l'anno; SPY 12,4 / 25,6): V1 12,5 / 20,2; V2 −4,5 / −11,6; V3 14,7 / 44,8; V4 10,4 / 35,4; V5 17,3 / 27,5;
  V6 13,7 / 28,8.
* **Controllo a caso** (V1, stessi titoli in altri giorni dello stesso mese, 500 estrazioni): lordo 15,4 punti base contro 2,4 di media (95°
  percentile 14,8; solo il 4% delle estrazioni fa meglio). Conto 14,2% contro 8,5% (95°: 14,6%). Il segnale c'è, ma è piccolo quanto i costi.
* **Costi** (conto di V1, % l'anno): entrata senza scarto 20,5; scarto ×1 17,3; ×2 (regola) 14,2; ×3 11,1; ×5 5,3. Uscita all'asta a 2 punti base:
  13,3. Il guadagno medio di V1 sopra lo SPY si annulla a **15,4 punti base** per operazione (entrata più uscita; la regola ne usa 12,4); per il
  rendimento composto, sotto lo SPY già ora, per pareggiare ne servirebbero circa 11 [stima per interpolazione].
  Lo scarto misurato alle 9:35 (11,5 punti base per lato) conferma l'ipotesi (12,0).
* **Concentrazione**: senza i 10 giorni migliori la parte a eventi di V1 passa da +12% a −57% (somma sui 9 anni) e il conto a 6,0% l'anno; V3 da +45% a
  +9%, conto 16,0%.
* **Correlazione** della parte a eventi (conto meno SPY) con le promosse 13, 20, 50, 56, 88, 96, 116: V1 da −0,13 a 0,23; V3 da −0,21 a 0,12
  (`risultati/accanto_correlazioni.csv`).

## Variante migliore e vicine
V3 (non fissata). Le vicine: V2 (stessi crolli senza filtro, al contrario) perde; l'entrata alle 9:31 o 10:00 la lascia fra 19,4% e 19,5%, stabile.
V5 (soglia −8%) è la migliore fra i compratori, con un terzo degli eventi non eseguibili alle 9:35 (blocchi di marzo 2020).

## Anomalie e possibili errori di dati
* 51 righe fra salti falsi e doppioni, tolte **dopo** i primi rendimenti (`VERIFICA.md`). I doppioni stanno nell'universo della prova 140.
* `acceptanceDateTime` della SEC è in UTC, non in ora di New York: chi lo legge come ora locale sbaglia (la frase delle regole va corretta).
* L'esame conta più giorni efficaci dei giorni veri (errore ricorrente numero 5): qui decide il t della V3.

## Varianti non previste che proporrei (non eseguite)
1. V3 senza i titoli che aprono sotto di 10% o più (divieto di vendita allo scoperto) e solo su titoli facili da prendere in prestito.
2. V3 divisa fra moduli dei risultati trimestrali (voce 2.02) e altri moduli.
Entrambe nascono dai numeri già visti: andrebbero giudicate solo sul periodo chiuso o in avanti.

## Domande aperte
1. La sessione principale vuole dare la V3 come idea nuova (con regole sue, scritte prima)? Ha numeri già visti sullo sviluppo.
2. I doppioni nell'universo della prova 140 cambiano qualcosa nella prova 13? Va controllato da chi ne è responsabile.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (20 punti). Le più pesanti: scarto delle 10:00 al posto delle 9:35 (che la prova 30 non ha); ordine non eseguito se non c'è
scambio fra le 9:35 e le 9:40; corti sotto 10 $ decisi sull'apertura; «senza modulo» solo se la società è stata trovata.
