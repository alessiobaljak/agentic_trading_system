# Prova 252: comprare dopo il richiamo di un'obbligazione convertibile (2016-2024)

## Riepilogo

**La prova non passa.** esame intero: no (t robusto 2,72 sotto 3; 2 anni in perdita: 2018 e 2022, al massimo 1).
Con i giorni efficaci mai sopra i giorni veri il t scende a 2,44: non passa comunque.
Gli eventi validi sono 39 (38 operazioni), sotto i 60: **troppo pochi per giudicare**.
Anni in perdita contati col guadagno composto oltre gli interessi: gli stessi due (2018, 2022).

| Condizione (V1, fissata) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 16,27% contro 14,60% l'anno; discesa -33,7% contro -33,7% (uguale) | passa |
| 2a. Probabilità di battere lo SPY | 0,59 (0,58 con i giorni veri) | non passa (0,80) |
| 2b. Probabilità sulla serie conto meno SPY, con lo sconto per 2 versioni | 0,90 | passa |
| 3. Rimescolato: giri in cui passa il criterio 1 | 29 su 100 (al massimo 5) | non passa |
| 4. Esame intero | t 2,72 (2,44); probabilità 0,99; 2 anni in perdita | non passa |

Il periodo 2025-2026 non è stato guardato.

## La prova come è scritta e scala di tempo

`REGOLE.md` (30 dicembre 2026), giornaliera. «Entrata all'asta di apertura della seconda seduta dopo il deposito»; «V1 (fissata) nella seduta della data di rimborso, al massimo 40 sedute; V2 dopo 20 sedute»;
«Ogni evento aperto toglie il 10% del conto allo SPY e lo mette nell'azione, al massimo 5 eventi insieme».

## Implementazione

`cerca.py`, `scarica_testi.py`, `lettore.py`, `eventi.py`, `prova.py`, `controllo_a_mano.py` in questa cartella. Commit non letto (l'incarico vieta la storia di git); niente salvato in git.
Per rifare: i cinque programmi in quest'ordine (`python3 -m stock.ricerca.prova_252.<nome>`). Dati scaricati in `stock/ricerca/dati/p252/` (91 MB). Seme 252.

## Dai depositi agli eventi

1404 depositi (1960 documenti, 713 società). Lettore: 918 senza avviso, 232 senza data fra 10 e 90 giorni, 201 non convertibili, 3 senza prezzo, 50 con avviso.
53 con avviso o senza prezzo: 39 validi; scartati 8 conversione non forzata (sotto 1,15), 3 prezzo di conversione non ricavabile, 2 stessa società entro 90 giorni, 1 senza serie di prezzi.
Dei 39 validi, 1 senza barra il giorno d'entrata (MDCO, 2020). Nessuno scartato per i posti pieni.
Validi per anno: 2016: 4, 2017: 4, 2018: 5, 2019: 4, 2020: 2, 2021: 7, 2022: 2, 2023: 4, 2024: 7.
Controllo a mano: 1 errore su 40 (primo campione), 0 su 40 (secondo, dopo le migliorie).

## Varianti provate

Due: V1 e V2 (`varianti.csv`, quattro righe perché il calcolo è stato rifatto una volta: `AMBIGUITA.md`, punto 22).

## Risultati

Conto da 10.000 $, 4 gennaio 2016 - 31 dicembre 2024, 2263 giorni.

| | V1 (rimborso, max 40) | V2 (20 sedute) | SPY |
|---|---|---|---|
| Valore finale | 38.733 $ | 37.485 $ | 34.001 $ |
| Rendimento annuo composto | 16,27% | 15,85% | 14,60% |
| Discesa più grande | -33,7% | -33,7% | -33,7% |
| Sharpe su 252 giorni (lordo di interessi) | 0,92 | 0,91 | 0,85 |
| Sharpe oltre gli interessi | 0,81 | 0,80 | 0,74 |
| t robusto (con i giorni veri) | 2,72 (2,44) | 2,68 (2,40) | |
| Operazioni; sedute medie | 38; 31 | 38; 20 | |
| Netto medio a operazione (mediana) | 5,8% (4,5%) | 4,4% (3,5%) | |
| Meno SPY a operazione, media (mediana) | 3,7% (2,4%) | 2,6% (1,3%) | |
| Operazioni meglio dello SPY | 61% | 53% | |
| «Coperta» (conto meno SPY): annuo, t | 1,5%, 1,31 | 1,1%, 1,37 | |
| Esame intero | no | no | |

Il costo è dentro i numeri (0,0043 $ per azione per lato, tasse sulle vendite, scarto zero in asta); il costo medio per operazione non è stato misurato a parte.

Anno per anno, V1 (conto / SPY): 2016 17,1/13,6; 2017 22,2/21,7; 2018 -2,9/-4,6; 2019 28,6/31,2; 2020 23,3/18,3; 2021 36,0/28,7; 2022 -18,7/-18,2; 2023 23,9/26,2; 2024 28,3/24,9 (%). Intero in `anni.csv`.

**Rimescolato** (100 giri): annuo mediano 14,05%; meno SPY a operazione mediano -1,07% contro +3,66% di V1; 4 giri su 100 battono il guadagno di V1 (e la media a operazione). Ma il criterio 1 passa in 29 giri, quindi il punto 3 non passa.

## Variante migliore e sensibilità

V1, la fissata. V2 è quasi uguale.

Le tre cose che «la fanno fallire» scritte nelle regole:
* **Meno di 60 eventi**: sì, 39.
* **Viene da 5 eventi o da un anno**: sì. Senza i 5 eventi migliori (AKTS 2020, Z 2024, INSM 2024, MOH 2018, SYNA 2021) V1 fa 14,19% contro 14,60% dello SPY e il criterio 1 non passa. AKTS da sola è il 63% del guadagno in dollari sopra lo SPY (1.887 su 2.978 $); 2020 e 2021 insieme il 75%.
* **Sparito dopo il 2020**: molto più debole. Meno SPY a operazione: 2016-2020 (18 operazioni) media 6,8%, mediana 3,3%; 2021-2024 (20) media 0,9%, mediana 2,0%.

## Anomalie e problemi

Bloccanti: nessuno nel calcolo.

Alti:
1. Solo 39 eventi validi: sotto il minimo di 60 scritto nelle regole, troppo pochi per giudicare.
2. Il guadagno sopra lo SPY dipende da pochi eventi: senza i 5 migliori sparisce.
3. La condizione 1 passa per poco significato: nel marzo 2020 non c'erano eventi aperti, quindi la discesa del conto è quella dello SPY; e passa anche con azioni estratte a caso in 29 giri su 100.

Medi:
* La ricerca a testo vede solo gli avvisi con le frasi esatte delle regole; quanti richiami veri restano fuori non è misurato.
* Senza prezzo di conversione o serie: Mentor Graphics, Equitrans (privilegiata), Security Federal; Expedia è un falso avviso (rimborso di obbligazioni non convertibili) finito fra gli scarti senza prezzo.
* Il valore d'asta di SPY all'apertura è quello di Yahoo.
* La tavola `dati/p176d_barre.parquet` (universo del rimescolato e prezzi di 38 eventi validi su 39) è stata usata come è: la sua completezza non è stata verificata qui.

Cosa non è verificato: che le regole siano salvate (controllato solo lo stato del file, non la storia di git); prezzo di conversione e data di ognuno dei 50 avvisi riletti per intero; i prezzi contro una seconda fonte; le quote intere (con frazioni).

## Varianti non previste che proporrei

Nessuna: con 39 eventi ogni ritocco sarebbe un adattamento.

## Domande aperte

Nessuna.

## Letture delle regole scelte

Tutte in `AMBIGUITA.md` (punti 1-24, con l'ora). Il punto 22 è stato scelto dopo aver visto i risultati e non cambia l'esito.
