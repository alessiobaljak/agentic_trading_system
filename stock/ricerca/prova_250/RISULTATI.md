# Prova 250: momento geografico. Risultati (30 dicembre 2026)

### Riepilogo
**Non passa.** Esame intero: **no** (V1: t 1,92 sotto 3; anni in perdita 2018 e 2022, al massimo 1). La V1 rende meno dello SPY degli stessi giorni.
Con i giorni efficaci mai sopra i giorni veri il t della V1 è 1,69: l'esito non cambia. Il 2025-2026 non è stato guardato.

| Lettura (V1) | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | 175,3% contro 228,6% (12,4% contro 14,7% l'anno); discesa -33,3% contro -33,7% | no |
| 2a. Probabilità di battere lo SPY, almeno 0,80 | 0,29 (0,31 con i giorni capati) | no |
| 2b. Probabilità della differenza con lo sconto, almeno 0,80 | 0,07 | no |
| 3. Segnale rimescolato: criterio 1 in al massimo 5 giri su 100 | 1 giro su 200. Superata solo perché quasi nessun portafoglio batte lo SPY: il totale mediano rimescolato (187,8%) è sopra la V1 (175,3%), che batte solo il 25% dei giri | sì (vuota) |
| 4. Esame intero | t 1,92; probabilità con lo sconto 0,92; 2 anni in perdita | no |

### La prova come è scritta, e scala di tempo
«F = somma, sui paesi esteri della società, di quota × (rendimento del mese del fondo del paese meno rendimento del mese dello SPY)». «Ordini a mercato all'apertura del primo giorno del mese dopo, tenuta un mese, pesi uguali».
«**V1, fissata**: 50% SPY + 50% le 40 società con F più alto»; V2: 100% le 40; V3: 100% SPY + 50% le 40 più alte - 50% le 40 più basse. Scala mensile. Regole intere in `REGOLE.md`.

### Implementazione
`scarica.py`, `paesi.py` (tabella `paesi.csv`), `fondi.py`, `dati.py`, `prova.py`. Commit: nessuno (l'incarico vieta di salvare in git). Seme 250. Ambiguità in `AMBIGUITA.md` (19:20 UTC, prima di ogni rendimento).

### Varianti provate
Tre versioni (V1, V2, V3), più due righe solo informative della V3 (prestito zero; debito compensato). Registro: `varianti.csv`.

### Passo 0 (`passo0.json`, `controllo_dati.json`)
* 40 archivi trimestrali della SEC (308-850 MB l'uno, 17,7 GB in tutto), uno alla volta e cancellati; dentro: sub, num, dim, tag, pre, ren, cal, txt. Restano 13 MB in `dati/p250/`.
* Moduli 10-K e rettifiche: 62.888; con quote geografiche utilizzabili: 15.220. Voci usate: Revenues 6.003, da contratti senza tasse 5.886, SalesRevenueNet 2.501, con tasse 939, merci 632. Scartati perché oltre 1,05: 741.
* Società ammissibili al mese: da 320 a 388 (mediana 368). Dal 2017 nessun mese su 95 sotto 150: la prova è misurabile.
* Quota delle 1.000 con dati: 45% (2016), 46, 47, 51, 51, 53, 53, 53, 53% (2024). Con estero almeno 20%: dal 32% al 38%.
* Quota estera finita in ACWX: **37%**; VGK 22%, VPL 10%, MCHI 9%, il resto sui singoli paesi.
* Correlazione media fra F e il rendimento a un mese del titolo stesso: 0,05.
* Prezzi: fondi senza buchi, scarto medio da Yahoo 0,02% al mese, nessun mese oltre 1%. Barre delle azioni: a campione su 200 titoli lo 0,16% dei giorni differisce di oltre 0,5% dai file scaricati a parte (1 titolo oltre il 5% dei giorni). La F di Apple di un mese rifatta a mano coincide.

### Risultati (2 maggio 2016 - 31 dicembre 2024, 2.182 giorni, da 10.000 $)
| | Totale | L'anno | Discesa | Sharpe | Finale | Sharpe oltre contanti | t (capato) | Prob. con sconto | Batte SPY | Differenza | Scarto e tasse l'anno | Prestito e debito l'anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | 228,6% | 14,7% | -33,7% | 0,86 | | | | | | | | |
| V1 | 175,3% | 12,4% | -33,3% | 0,67 | 27.527 $ | 0,58 | 1,92 (1,69) | 0,92 | 0,29 | 0,07 | 0,46% | 0,01% |
| V2 | 124,4% | 9,8% | -35,5% | 0,51 | 22.440 $ | 0,42 | 1,40 (1,24) | 0,83 | 0,14 | 0,07 | 0,92% | 0,01% |
| V3 | 94,0% | 8,0% | -35,9% | 0,46 | 19.403 $ | 0,37 | 1,27 (1,08) | 0,79 | 0,10 | 0,00 | 0,78% | 4,54% |

Solo informazione, V3: con prestito zero 114,8% (discesa -35,9%); con il debito compensato dal ricavato dei corti 144,4% (-35,8%).

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 9,8 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| V1 | 11,5 | 22,5 | -9,0 | 38,1 | 25,6 | 17,5 | -18,3 | 18,9 | 11,9 |
| V2 | 13,2 | 23,2 | -13,3 | 45,0 | 33,0 | 6,9 | -18,8 | 11,1 | -0,1 |
| V3 | 6,7 | 17,9 | -10,6 | 28,5 | 19,7 | 14,5 | -23,1 | 11,8 | 13,9 |

Anni in perdita col guadagno composto oltre gli interessi: V1 2018, 2022; V2 2018, 2022, 2024; V3 2018, 2022. Gli stessi dell'esame.
Esame: V1 «no (t robusto 1.92 sotto 3; 2 anni in perdita)»; V2 «no (t 1.40; 3 anni)»; V3 «no (t 1.27; probabilità con lo sconto 0.79; 2 anni)».
V3: 557 corti su 4.160 (13%) non si aprono con 10.000 $; dei corti scelti, oggi l'84% è facile da prestare, il 7% no, il 9% non è nell'elenco. Nessuna chiusura forzata, conto mai sotto zero.

### Variante migliore e sensibilità
La V1, che ha anche meno azioni scelte dal segnale: più peso si dà al segnale (V2) più il risultato peggiora; togliere i 40 più bassi (V3) non aiuta. Il segnale non aggiunge niente rispetto a un F dato a caso.

### Anomalie e possibili errori di motore o dati
Bloccanti: nessuno trovato. Alti: nessuno trovato.
* Medio: società grandi senza dato perché pubblicano la geografia solo insieme ad altri assi o in modo incompleto (per esempio McDonald's, Philip Morris; Nike risulta con estero zero). Segue la regola «solo l'asse geografico».
* Medio: i paesi senza fondo vanno in ACWX anche se europei (Booking: circa 72-79% nei Paesi Bassi).
* Medio: la tabella dei paesi è scritta da un programma con regole sui nomi (1.717 nomi), controllata a occhio sui più frequenti, non tutti.
* Medio: il 9% delle 1.000 più scambiate resta senza società; dai nomi più frequenti sono soprattutto società estere (Novo, Novartis, TSMC), che non entrerebbero comunque.
* Basso: un titolo che smette di quotare resta all'ultimo prezzo fino al ricambio.
* L'esame conta più giorni efficaci (2.813 per la V1) dei giorni veri (2.182): per questo il t capato è riportato accanto.

### Non verificato
Nessuna revisione. Non controllato che le regole fossero in git prima del calcolo. Le barre delle azioni vengono da un file già in casa (`p176d_barre.parquet`) di cui non ho rifatto lo scarico. Il legame serie-società e le quote non sono stati controllati società per società. Nessun test automatico scritto per questo codice.

### Varianti non previste che proporrei
Nessuna.

### Domande aperte
Nessuna.

### Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`, punti 1-19.
