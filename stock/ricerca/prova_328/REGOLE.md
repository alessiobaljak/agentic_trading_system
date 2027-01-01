# Prova 328: a novembre, comprare i perdenti che i fondi comuni hanno dovuto scaricare prima del 31 ottobre

Scritta il 1° gennaio 2027 (scout delle azioni), prima di ogni calcolo. Nessun rendimento guardato. **In fondo alla fila**: una volta l'anno, il conto a mente non arriva allo SPY.

## Perché dovrebbe funzionare, e la fonte
Per legge (riforma fiscale del 1986) l'anno fiscale dei fondi comuni americani, ai fini della distribuzione dei guadagni, chiude il 31 ottobre: vendono i titoli in perdita prima di quella data per motivi di tasse, non di valore. Finita la vendita la pressione sparisce.
Gibson, Safieddine, Titman, «Tax-Motivated Trading and Price Pressure: An Analysis of Mutual Fund Holdings», Journal of Financial and Quantitative Analysis 35(3), 2000: https://ideas.repec.org/a/cup/jfinqa/v35y2000i03p369-386_00.html (lo studio dice che i fondi tendono a spalmare le vendite; la misura del rimbalzo di novembre non è stata letta).
Parenti per nome: azioni 136 (rimbalzo di gennaio, vendite per le tasse dei privati). Domanda diversa: altra data, altri venditori.

## Dato, universo, segnale
- Prezzi: `ricerca/dati/barre_tutte.parquet`, `legame_tutte.parquet`, `rettifiche.correggi()`; in casa dal 2016, nessuno scarico.
- Universo: società americane fra le 1.500 più scambiate (media 60 giorni), prezzo almeno 5 $, senza fondi quotati e chiusi.
- Segnale, noto alla chiusura dell'ultima seduta di ottobre (si decide sui prezzi delle 15:45 e si compra in asta, o sui dati fino alla seduta prima: vale la seconda): i 40 titoli col rendimento peggiore dall'inizio dell'anno alla penultima seduta di ottobre.

## Entrata, uscita, quote, spese
- Entrata: asta di chiusura dell'ultima seduta di ottobre. Uscita: asta di chiusura dell'ultima seduta di novembre.
- 40 posizioni uguali, 100% del conto comprato; IWM venduto allo scoperto per lo stesso valore (totale 200%). Con 10.000 $ la quota è 250 $: si comprano anche frazioni; IWM a quote intere.
- Nel resto dell'anno contanti con interessi.
- Spese di `stock/README.md`: 0,05% per lato (0,02% IWM e le 100 più scambiate), aste più 0,0043 $ per azione, prestito 3% su IWM (accanto zero e cinque volte), dividendi, tasse di vendita, margine.

## Versioni (3), fissata la V1
- **V1 (fissata)**: sopra.
- V2: in più, a ottobre, vendute allo scoperto le 20 peggiori al 30 settembre (2,5% l'una), coperte con IWM comprato, fino alla penultima seduta di ottobre (regola 201: chi scende del 10% in giornata non si vende quel giorno né il seguente).
- V3: SPY al 100% tutto l'anno, più V1 a metà a novembre.

Coerenza con l'esame: V1 è coperta e negli altri undici mesi è in contanti: un anno di borsa in forte calo può chiudere in guadagno.
Conto a mente: 1 occasione l'anno × ipotesi 3% netto in un mese × tutto il conto = 3%, più circa 2% di interessi = circa 5%: **sotto lo SPY**. Casi: 360 posizioni in 9 anni, ma solo 9 mesi indipendenti: t da 3 molto difficile.

## Lettura scritta prima (2016-2024)
1. Criterio del proprietario: V1 più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato (40 titoli a caso dell'universo, stesse date): il criterio passa al massimo 5 giri su 100.
4. Esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto, solo informazione: la stessa regola a fine maggio (nessun motivo fiscale), per vedere se è solo il rimbalzo dei perdenti.

## Nel 2025-2026 e cosa la fa fallire
Passa se, con lo stesso codice, rende più dello SPY degli stessi giorni con discesa non peggiore (due soli novembre: dirlo). Fallisce se le vendite sono spalmate nell'anno (come dice lo studio), se i perdenti continuano a perdere, o se è solo il rimbalzo generico.
