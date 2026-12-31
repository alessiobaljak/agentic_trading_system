# Prova 270: i settori clienti e fornitori arrivano in ritardo. Risultati 2016-2024

## Riepilogo
**Non promettente. Esame intero: no.** La versione fissata (V1) rende meno dello SPY con una discesa più grande. Il 2025-2026 non si apre.

## La prova come è scritta e scala di tempo
`REGOLE.md` (non copiato qui). Scala: un mese; decisione all'ultima chiusura del mese, asta di apertura del mese seguente; serie giornaliera
dal 4/1/2016 al 31/12/2024 (2264 giorni); conto di 10.000 $. Letture scelte: `AMBIGUITA.md`.

## Implementazione
`scarica.py`, `controlli.py`, `tavole.py`, `calcolo.py` (stampa soltanto; seme 270). Nessun salvataggio in git, storia di git non letta:
**non è verificato che le regole siano committate**. Dati in `stock/ricerca/dati/p270/` (5,6 MB).

## Varianti provate
3, registrate in `varianti.csv`. Pesi: `pesi_2016_2024.md`.

## Risultati
| Serie | Annuo composto | Discesa più grande | Sharpe oltre i contanti | 10.000 $ diventano |
|---|---|---|---|---|
| V1 | 11,43% | -46,13% | 0,515 | 26.450 |
| V2 | 9,45% | -28,58% | 0,463 | 22.507 |
| V3 | 8,32% | -49,01% | 0,386 | 20.506 |
| SPY | 14,63% | -33,72% | 0,745 | 34.090 |
| 24 fondi a pesi uguali | 11,92% | -42,16% | 0,565 | 27.496 |

| Versione | P battere SPY (a) | P differenza, 3 versioni (b) | t robusto (giorni veri) | P esame con sconto | Anni in perdita (somma / composto) |
|---|---|---|---|---|---|
| V1 | 0,233 (giorni veri 0,248) | 0,169 | 1,65 (1,54) | 0,913 | 2018 / 2018, 2022 |
| V2 | 0,152 (0,201) | 0,020 | 1,70 (1,39) | 0,888 | 2018, 2022 / 2018, 2022 |
| V3 | 0,124 (0,143) | 0,042 | 1,25 (1,16) | 0,838 | 2018 / 2018 |

Con il guadagno composto V1 ha **due** anni in perdita oltre gli interessi (l'esame, che somma i giorni, ne conta uno).

### La lettura scritta prima (V1)
1. Più dello SPY con discesa non superiore: **no** (11,43% contro 14,63%; -46,13% contro -33,72%).
2. Le due probabilità almeno 0,80: **no** (0,233 e 0,169).
3. Più dei 24 fondi a pesi uguali: **no** (11,43% contro 11,92%).
4. Segnale rimescolato: **sì** nella forma scritta (0 giri su 200 passano il punto 1). Non dice che il segnale serva: 93 giri su 200 rendono
   più di V1 (mediana 11,27%, 95° percentile 15,56%).
5. Esame intero: **no** (t robusto 1,65 sotto 3).

V1 anno per anno, V1 / SPY / 24 uguali, rendimento composto in %: 2016 17,8/13,9/22,1; 2017 13,5/21,7/16,8; 2018 -12,6/-4,6/-12,3;
2019 17,8/31,2/23,9; 2020 1,3/18,3/10,4; 2021 21,3/28,7/31,6; 2022 1,9/-18,2/-7,8; 2023 25,7/26,2/19,0; 2024 22,1/24,9/11,3.

### Costi (per anno, sul conto)
V1: commissione per azione 0,14%, tasse 0,02%, 18,3 volte il conto scambiato. V2: in più debito 3,44% e prestito 1,48%; 540 corti, nessuno
non apribile con 10.000 $ (aperto in media il 97% del voluto); nessuna chiusura forzata.

### Solo informazione (non sono versioni)
| Serie | Annuo | Discesa | Sharpe |
|---|---|---|---|
| Rendimento proprio del fondo al posto del segnale, come V1 | 10,13% | -46,26% | 0,457 |
| V2 con prestito zero | 11,04% | -28,49% | 0,538 |
| V2 con debito compensato dal ricavato | 13,12% | -28,32% | 0,635 |

## Variante migliore e sensibilità
V1 (la fissata) è la migliore per rendimento e Sharpe. V3 (solo clienti) è peggiore di 3 punti l'anno. Nessuna batte lo SPY in rendimento.

## Anomalie e possibili errori di motore o dati
* Controllo del conto: V1 senza spese coincide con il guadagno mese per mese da apertura ad apertura (2,683609).
* Fattore 3 per ITA (frazionamento dopo il 2024): dalla memoria, non verificato. Tocca solo commissioni e quote dei corti.
* Prezzo vero ricostruito confrontato coi grezzi Alpaca già salvati per 6 fondi (OIH, XRT, IGV, IYZ, KBE, PEJ): mediana 1,000; OIH differisce
  oltre l'1% in 2 giorni di marzo 2020. Gli altri 18 non sono confrontati.
* L'apertura di Yahoo non è confrontata con l'asta ufficiale. Gli ordini frazionari di Alpaca non entrano nelle aste.
* CARZ 16 giorni e PEJ 3 a volume zero. XRT non ha clienti nella tavola; IHF ha vendite agli altri fondi di pochi milioni.
* `esame` conta più giorni efficaci dei giorni veri (2582, 3405, 2654 contro 2264): con i giorni veri l'esito non cambia.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.
