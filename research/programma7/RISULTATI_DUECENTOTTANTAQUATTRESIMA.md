# Risultati della prova 284: miscela di F5, G1 e G11 con la tendenza (solo sviluppo, 4 gennaio 2021 - 29 dicembre 2024)

### Riepilogo
Esito secondo l'esame scritto prima: **NON promettente**. Il punto 2 (concentrazione più bassa di almeno 10 punti) fallisce in tutte e 4 le miscele: la quota delle 5 settimane migliori scende da 0,301 (F5T sola) solo a 0,27-0,29 (al massimo 3 punti). Gli altri punti passano (Sharpe, discesa, anni, mese, esame in vigore PROMETTENTE per tutte). Le miscele non perdono guadagno (composto da 80 a 94 volte contro 85). Nessuna credibilità giudicata.

### La prova come è scritta e scala di tempo
Regole `DUECENTOTTANTAQUATTRESIMA.md` (commit 8900eb3): quattro miscele a quote fisse (A 70/30 F5T-G1T; B 50/50; C 50/25/25 con G11T; D un terzo ciascuna), ribilancio ogni lunedì 00:00, spese solo sulla parte scambiata, ogni strategia col suo stop dentro la sua serie. Scala: settimanale, con conti a rendimento giornaliero delle serie già calcolate. Verifica: `verifica_duecentottantaquattresima.md`.

### Implementazione
`research/programma7/duecentottantaquattresima.py` (commit di base 8900eb3, file non ancora committati dalla sessione principale). Serie usate: F5T = 282 variante C (`giorni_F5T_C`), G1T = 275 T1_s, G11T = 278 T1_s; riferimento F5/G1 senza tendenza = 282 `F5_R_minuto` e 275 `base_G1_275`. 1.456 giorni, 208 settimane, tutte fino al 29 dicembre 2024 (`vault.controlla_serie` passato).

### Varianti provate
4 varianti (A, B, C, D) più 2 riferimenti (F5T sola, F5 e G1 senza tendenza 50/50). Registro: `research/trials/duecentottantaquattresima.csv` (6 righe, nessun errore). Serie: `risultati_duecentottantaquattresima/giorni_<variante>.csv.gz`; `tabella.json`, `esame.json`.

### Risultati (composto = guadagno 2021-2024; Sharpe sulle settimane, 2021-2024; discesa sui chiusi di giornata)
| | composto | Sharpe sett. | Sharpe giorni 365 | discesa | 5 sett. migliori (log) | sett. in perdita | sett. per l'80% | mese peggiore | peggior anno | spese ribilancio (punti/anno) |
|---|---|---|---|---|---|---|---|---|---|---|
| F5T sola | +8.500% | 2,12 | 2,29 | -35,0% | 0,301 | 88 | 19 | -23,9% | +152% | 0 |
| F5 e G1 senza tendenza 50/50 | +2.208% | 2,02 | 2,14 | -43,7% | 0,298 | 85 | 20 | -25,2% | +22% | 0,004 |
| A | +8.402% | 2,27 | 2,45 | -30,0% | 0,288 | 91 | 22 | -16,9% | +135% | 0,010 |
| B | +8.007% | 2,30 | 2,48 | -26,5% | 0,283 | 91 | 23 | -13,5% | +122% | 0,012 |
| C | +9.432% | 2,38 | 2,61 | -25,2% | 0,271 | 89 | 24 | -13,3% | +126% | 0,016 |
| D | +9.294% | 2,38 | 2,61 | -25,8% | 0,269 | 88 | 24 | -11,7% | +100% (2023) | 0,016 |

Criteri uno per uno (contro F5T sola): 
1. Sharpe non più basso: A, B, C, D sì (2,27; 2,30; 2,38; 2,38 contro 2,12).
2. Concentrazione più bassa di 10 punti: **no per tutte** (differenze 1,3, 1,8, 3,0, 3,2 punti). Anche sul 2022-2024 no (F5T 0,359; A 0,367, B 0,382, C 0,388, D 0,411: peggio, non meglio).
3. Discesa non oltre 3 punti più profonda: sì (meglio di 5-10 punti); ogni anno positivo: sì; nessun mese sotto -25%: sì.
4. Esame in vigore (4 miscele nel conto, una famiglia): PROMETTENTE per tutte. Probabilità 0,909 (A), 0,923 (B), 0,941 (C), 0,941 (D); t robusto 4,0-4,1; settimane efficaci 157-163.
5. Anche scritti: settimane di perdita, peggior anno e settimane per l'80% nella tabella. La regola «non passa se rende meno di metà con Sharpe più basso» non scatta (composto 0,94-1,11 volte quello di F5T; rapporto dei logaritmi 0,99-1,02).
Tutti i punti insieme: falso per A, B, C, D (solo per il punto 2).

### Variante migliore e sensibilità
Per Sharpe e discesa la migliore è C (2,38; -25,2%), D uguale. Ma nessuna passa l'esame scritto prima, quindi «migliore» non vale una proposta. Sensibilità: A, B, C, D danno gli stessi esiti sui punti 1, 3, 4 e lo stesso fallimento sul 2; il risultato non dipende dalle quote. Sul concentramento il motivo è semplice: le 5 settimane migliori delle miscele restano in gran parte quelle di F5T (stessi giorni di mercato forte), quindi la diversificazione fra strategie che decidono su calendari diversi non spalma i guadagni come attesi. Le miscele migliorano però la discesa e il mese peggiore in modo netto.

### Anomalie e possibili errori
Nessuna. Controlli: capitale finale di F5T-C e delle serie come nei loro rapporti (86,00; 62,97; 107,19). Le spese di ribilancio sono trascurabili (0,01-0,02 punti l'anno): le due letture possibili dello scarto di prezzo non cambiano niente.

### Varianti non previste che proporrei (non eseguite)
* Miscela con G1T T1_m (a metà peso, citata nel brief) al posto di T1_s.
* Misurare la concentrazione anche sulla differenza contro F5T come nella revisione della 282, per vedere se il vantaggio della tendenza sta altrove; la miscela non toglie però le 5 settimane.

### Domande aperte
* La soglia dei 10 punti era una stima scritta prima: i numeri dicono che la diversificazione fra queste serie dà 1-3 punti. Decide la sessione principale se la miscela, che migliora Sharpe, discesa e mese peggiore ma non la concentrazione, vada altrove (per esempio come tema di allocazione), non qui.
* Letture scelte (dettaglio in `verifica_duecentottantaquattresima.md`): F5T = 282-C; concentrazione = ripiego delle regole sulle 208 settimane 2021-2024 (anche 2022-2024 scritto); Sharpe del punto 1 sulle settimane; costo del ribilancio 0,07% (0,05% + 0,02%) sulla parte scambiata; discesa e mesi sui chiusi di giornata.
