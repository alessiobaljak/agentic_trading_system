# Verifica della prova 286 (funding e tendenza in un solo punteggio) — 21 dicembre 2026

Modalità verifica: nessun rendimento calcolato, nessuna regola, registro, motore o caricatore toccato. Letti: `DUECENTOTTANTASEIESIMA.md` (commit 64da7d5, committato),
`DUECENTOCINQUANTASETTESIMA.md` («Chiuso prima del calcolo»), `duecentocinquantasettesima.py` (`contesto`), `duecentosettantacinquesima.py` (`tendenze`, `pesi_e`, `pesi_sm`),
`duecentosettantottesima.py` (intero), `verifica_duecentosettantottesima.md`, `ventiquattresima.pesi_banda`, `ottava.sigma_30`, `asticella.esame/mazzo`.
Controlli sui dati dello sviluppo (`vault.pannello_sviluppo`, solo con script, solo conteggi, quote di monete e ranghi: nessun rendimento) con lo script
`/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/ver286b.py` (usa `contesto()` della 275).

## Esito: eseguibile SÌ, con le 11 scelte qui sotto (nessuna cambia le regole, tutte le chiudono)

Il motore, il filtro T1_s e il pannello di sviluppo ci sono e si importano senza modifiche. La parte nuova è solo: calcolo di D, punteggio P, `pesi_e(P, ...)` senza filtro.
I pesi senza filtro di `pesi_e` ridanno già W1 e W5 esatti (controllo della 275 e della 278).

## Ambiguità e scelta proposta

**1. Nomi dei file della consegna (errore di scrittura nelle regole).** Le regole dicono `duecentottantaduesima` (è la prova 282, i cui file esistono già: `duecentottantaduesima.py`,
`RISULTATI_DUECENTOTTANTADUESIMA.md`, `risultati_duecentottantaduesima/`, la sua riga in `trials/`). *Scelta*: usare `duecentottantaseiesima` ovunque
(`duecentottantaseiesima.py`, `RISULTATI_DUECENTOTTANTASEIESIMA.md`, `risultati_duecentottantaseiesima/`, `research/trials/duecentottantaseiesima.csv`). Le regole sono congelate: la correzione va scritta qui e nei risultati; scrivere con il nome vecchio sovrascriverebbe la 282.

**2. Volatilità a 30 giorni.** *Scelta*: la stessa `ottava.sigma_30` che la strategia usa per i pesi (deviazione standard, ddof 1, dei rendimenti chiusura su chiusura dei 30 giorni prima del giorno di decisione, almeno 20 validi, altrimenti NaN). Non guarda il giorno stesso. D = (C[i−1] − m20) / m20 / sigma, con m20 = media di C[i−20..i−1] (almeno 20 chiusure, come `tendenze` della 275: il segno di D è quello di T1, controllo di coerenza).

**3. Dato mancante di D (verificato: circa 1% delle coppie moneta-giorno: G1 1.349 su 135.086; F5 185 su 19.298; righe con meno di 5 monete: 0).** Se D manca (meno di 20 chiusure, buco, indici negativi nelle prime righe di F5) *scelta*: rango di D = 0,5 (neutro); la moneta resta nell'universo e nel rango del funding. Perché: l'alternativa «escludere la moneta» cambia l'universo e con w = 1 il punteggio **non** ridà la base (provato: non uguale); con 0,5 neutro w = 1 ridà W1 e W5 **esattamente** (provato). Controllo di partenza che ferma la prova se fallisce: `pesi_e(P(w=1)) == W0` con uguaglianza esatta, per G1 e F5.

**4. Rango del funding.** Le regole dicono «1 − rango_funding, alto = da vendere». *Scelta*: si usa il rango percentuale (pandas `rank(pct=True)`, medie sui pari) del segnale della strategia già con segno «alto = da comprare» (G1 e F5: −funding a 7 giorni), cioè lo stesso `ct` della base; è lo stesso ordine di «1 − rango del funding» ma senza lo scarto di 1/n dei pari. Per lo stesso motivo il rango di D è `rank(pct=True)` di D tra le monete dell'universo del giorno. P = w·rango_ct + (1−w)·rango_D.

**5. Come si costruisce il portafoglio da P.** *Scelta*: `pesi_e(P, U, sig, None)` della 275 (= `pesi_banda`): rango percentuale di P tra le monete valide, comprati = entrata sopra l'80%, restano finché ≥ 60%; venduti = entrata sotto o pari al 20%, restano finché ≤ 40%; peso = inverso della volatilità normalizzato per lato, poi ×1,5 per lato (300%), stato che passa al giorno (G1) o al lunedì (F5) dopo. Universo, `sig > 0`, minimo di monete dell'universo (`te.MIN_MONETE`) come la base. Banda, spese, stop e funding quelli del motore ufficiale.

**6. «Regola dei 5 monete per lato».** Qui nessun filtro toglie monete, quindi la regola dei 5 della 275 **non entra** (non c'è nulla da spegnere). Misura dei lati: per le 4 varianti si scrive solo il numero medio di monete per lato (verificato sul pannello: 24-27 contro 25-27 della base, mai sotto 5 per costruzione della banda). Se si volesse la regola dei 5 anche qui va scritto da voi: non l'ho applicata.

**7. Cancello 0 (solo passa/non passa, provato con lo script).** Definizione proposta: per ogni lato (comprati, venduti) e per ogni strategia, ogni giorno (G1) o lunedì (F5) con lato non vuoto sia in P sia nella base: quota = monete del lato di P che sono sullo stesso lato della base / monete del lato di P; media sui giorni (G1 1.456; F5 le 208 righe da `righe[0]`; i risultati con il conto sul totale delle coppie differiscono meno di 0,5 punti). Si ferma la variante se **uno dei due lati** supera 85%. Correlazione per rango = Spearman giornaliero tra P e il segnale (la base) tra le monete valide, media dei giorni (si scrive e basta, la soglia è solo sulla quota).
**Attenzione, esito vicino alla soglia (non è un rendimento)**: w = 0,5 passa largamente (quote 61-65%, correlazione ~0,71); w = 0,75 ha quote 82,5-84,7% (G1 comprati 83,3, venduti 84,6; F5 comprati 84,7, venduti 82,5) e correlazione ~0,95: passa **per meno di mezzo punto** con questa definizione, mentre con l'indice di Jaccard (intersezione/unione) sarebbe 71-76%. Con 0,5 neutro al posto di escludere, gli stessi numeri; la scelta del punto 3 e la definizione contano. Va deciso prima del calcolo e non cambiato dopo. Se il cancello ferma una variante, si registra con esito «fermata dal cancello 0» e non si simula.

**8. Scelta di w sul 2021.** Le regole non dicono con quale misura. *Scelta* (come 275/278): per strategia, w con rendimento composto 2021 più alto in corsa continua dal 4 gennaio 2021 (stesso motore, stop e ripartenza «giusto»); parità se la differenza è sotto 0,1 punti percentuali, poi w = 0,5 (più vicino a pari peso, come Asness et al.); scritta in `scelta_2021.json` prima di ogni misura 2022-2024. Entrambi i w si calcolano e si registrano comunque (4 varianti); la scelta decide solo quale w si giudica con i 5 punti.

**9. Dove cadono i 5 punti (2022-2024).** Come la 278: rendimento composto dal valore a fine 2021; anni 2022, 2023, 2024 (≥ 2 su 3 meglio della base); Sharpe su 365 giorni dai giorni del 2022-2024; somma dei giorni con rendimento < 0 (stretto) nel 2022-2024, «più piccola» = meno negativa; discesa oraria sul 2021-2024 intero (`discesa_con_chiusure_orarie`, come la 278: le regole dicono 2022-2024 ma il motore la dà per tutta la corsa continua). Giorni di F5 = `s["E"]` di `simula` (1.456 valori), righe di F5 tutte le 260 (le prime 52 con pesi dove ci sono, misure dalle 208 da `righe[0]`), come nei punti 2, 3, 6, 7 della verifica della 278.

**10. Esame (punto 5).** Il pacchetto `nuove` ha 4 serie settimanali lunedì-lunedì (come 275/278) con nomi che cominciano per numero della prova: `"286 G1_w0.5"`, `"286 G1_w0.75"`, `"286 F5_w0.5"`, `"286 F5_w0.75"` (la 286 non è ancora in `asticella.serie_programma7`; così `_numero_prova` la riconosce e le 4 stanno nel conto). Candidate = le due scelte, con `numeri_settimana`, `annuo`, `per_anno` come la 278; chiamata unica `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, e «PROMETTENTE» con ogni anno composto positivo (2021-2024). Accanto, senza peso, la chiamata con le sole 2 varianti di ogni strategia, come la 278. Famiglia: l'esame le raggruppa per correlazione, non per nome; «la famiglia della 275» si legge come il conto di N con le serie del mazzo di oggi.

**11. Confronto aggiunto contro T1_s (G1 prova 275, F5 prova 278).** (a) T1_s di F5 non è la variante scelta dalla 278 (fu T2_e): le regole dicono T1_s per entrambe, quindi si usa `F5_T1_s` di `risultati_duecentosettantottesima/giorni_F5_T1_s.csv.gz`; per G1 `giorni_T1_s.csv.gz` della 275. (b) *Scelta*: si **ricalcolano** con le funzioni importate e non modificate (`d275.tendenze`/`d278.tendenze278`, `pesi_sm(W0, sig, tend["T1"], "s")`, stessi stop e costi) e si controlla che i giorni coincidano con i file salvati (differenza massima sotto 1e-9; se no ci si ferma, perché sarebbe cambiato il motore o il pannello). (c) Il confronto usa gli stessi 5 punti con T1_s al posto della base, scritti in tabella accanto; il verdetto «promettente» resta quello dei 5 punti contro la base senza filtro. Anni positivi e rapporto come richiesto; l'esame di T1_s è quello già in vigore (nel mazzo come «275 T1_s» e «278 F5_T1_s»), non si rifà.

Altre letture (senza ambiguità vere): seme 0 come 275/278 (nessuna parte casuale); la base senza filtro si controlla contro `base_G1.csv.gz` e `base_F5.csv.gz` della 257 entro lo 0,1% (le due basi della 278 ridanno differenza 1e-16, stop e giorni fermi identici); le righe di controllo e riferimento (basi, T1_s) si registrano come «controllo» o «riferimento», non come varianti: le varianti restano 4.

## Tempi di calcolo stimati (dalla 278: 26 simulazioni in 732 s, circa 28 s l'una; contesto 3 s)
2 basi + 2 T1_s ricalcolati + 4 varianti = 8 simulazioni, circa 4 minuti; due chiamate dell'esame (principale e con 2 serie per strategia) più la tabella contro T1_s, circa 5-6 minuti; totale circa **10-12 minuti**. Cancello 0: meno di 10 secondi.

## Varianti non previste che propongo (non eseguite)
Nessuna. (Un w tra 0,5 e 0,75 non si prova: le regole dicono «nessun altro w».)

## Domande aperte
1. Confermare che i file della consegna sono quelli della 286 (punto 1).
2. Confermare la definizione della quota del cancello 0 (punto 7): con w = 0,75 la scelta decide se la variante passa per meno di mezzo punto.
3. Confermare rango 0,5 per D mancante (punto 3) e la scelta fra pari su w = 0,5 (punto 8).
