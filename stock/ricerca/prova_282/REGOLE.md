# Prova 282: comprare alla riapertura dopo la pausa al ribasso della borsa

Scritta il 31 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Quando un titolo cade troppo in fretta la borsa lo ferma per almeno 5 minuti (regola americana delle bande di prezzo, «Limit Up - Limit Down»).
Prima e durante la pausa vende chi è costretto o spaventato (ordini di stop, ordini a mercato, coperture forzate) e chi offre liquidità si tira
indietro. Chi compra alla riapertura incassa il premio per prestare liquidità in quel momento. Chi paga: chi vende senza guardare il prezzo.
Fonti:
* Hautsch e Horvath, «How effective are trading pauses?», Journal of Financial Economics 131 (2019), 378-403: le pause migliorano la formazione
  del prezzo durante la pausa, ma dopo lasciano più volatilità e scarto denaro-lettera più largo. **È anche il rischio principale**: lo studio non
  promette un rimbalzo.
* Video di operatori sulle pause (contano solo come idea di regola; la pagina non è stata letta): «The ONLY Halt Trading Strategy You Need»,
  https://www.youtube.com/watch?v=FchWSzr4MV8 ; «How to effectively trade stock halts», https://www.youtube.com/watch?v=Si7oIpVvujg
  (autori e date non letti).

Parenti (solo nome): azioni 37 e 127 (rotture in giornata), 151 (crolli d'apertura senza notizia), 168 (ordini sotto il prezzo all'asta d'apertura).
Domanda diversa: l'evento è la pausa imposta dalla borsa a metà seduta, l'entrata è dopo la riapertura.

## Dati
* Barre al minuto di Alpaca (piano gratuito, dal 2016, anche società uscite): solo per i titoli-giorno candidati.
* Prezzi giornalieri e società: `ricerca/serie_complete.py` (`barre_complete.parquet`, `attacca_serie()`), con `correggi()` di `ricerca/rettifiche.py`;
  barre a volume zero tolte.
* Controllo, non segnale: elenco delle pause di NYSE, gratuito, tutte le borse
  (`https://www.nyse.com/api/trade-halts/historical/download?haltDateFrom=AAAA-MM-GG&haltDateTo=AAAA-MM-GG`, colonna Reason = «LULD pause»).
  Provato il 31/12: risponde per il 12/3/2020 (787 righe) e l'1/3/2024; vuoto per l'1/3/2017 e l'1/3/2019. Da che data parta non è verificato.
* Solo giorni fino al 31/12/2024.

## Universo
Azioni ordinarie americane (fondi quotati, fondi chiusi, warrant e diritti esclusi con elenco scritto prima): le 1.500 più scambiate per mediana del
controvalore nelle 20 sedute precedenti, chiusura del giorno prima almeno 5 $.

## Segnale (noto alla prima barra dopo la riapertura)
1. Candidati: titoli-giorno con minimo almeno l'8% sotto la chiusura precedente (serve solo a scegliere cosa scaricare: chi ha una pausa senza
   arrivare a -8% nel giorno resta fuori, e va detto).
2. Pausa riconosciuta sulle barre al minuto, con la stessa regola in tutti gli anni: nessuna barra per almeno 5 minuti di fila dentro la seduta, e
   chiusura dell'ultima barra prima del buco almeno il 5% sotto la media delle chiusure dei 5 minuti che la precedono **oppure** almeno il 5% sotto
   l'apertura della barra di 5 minuti prima. La riapertura è la prima barra dopo il buco.
3. Solo riaperture fra le 09:45 e le 15:30 di New York, solo la prima pausa del titolo in quel giorno.
4. Controllo obbligatorio prima dei rendimenti: su 20 giorni del 2020-2024 presi a caso, quota delle pause riconosciute presenti nell'elenco NYSE e
   quota delle pause al ribasso dell'elenco (nell'universo) ritrovate. Se una delle due è sotto l'80%, fermarsi e scriverlo.
5. Conteggio prima dei rendimenti: eventi per anno. Sotto 100 eventi totali, fermarsi.

## Entrata, uscita, quote, spese
* Entrata: acquisto all'apertura della barra di un minuto **successiva** a quella di riapertura.
* Uscita: asta di chiusura dello stesso giorno (chiusura ufficiale). Nessuna posizione di notte.
* Ordine di arrivo; a pari minuto prima il più scambiato. Posizioni non aperte perché il conto è pieno: contate e scritte.
* Spese: commissione 0, tasse SEC e FINRA sulle vendite, contanti fermi agli interessi come in `esame.py`. Scarto e slittamento **0,20% per lato**
  all'entrata (più prudente di `stock/README.md`, perché dopo una pausa lo scarto è largo), 0 in asta di chiusura. Accanto, fuori dall'esame:
  0,05% e 0,50% all'entrata.
* Conto 10.000 $, solo quote intere nel controllo «quante non si aprono».

## Versioni (tre, scritte prima)
* **A (fissata)**: solo le pause; ogni posizione 25% del conto, al massimo 4 insieme; il resto in contanti.
* B: le stesse operazioni sopra SPY al 100% sempre tenuto (debito solo in giornata, nessun interesse; controllo del margine in giornata).
* C: come A, ma uscita 60 minuti dopo l'entrata (mai oltre le 15:55), con 0,20% anche in uscita.

## Lettura, scritta prima
La versione A passa solo se tutte:
1. criterio del proprietario 2016-2024: rende più dello SPY (totale, con dividendi) degli stessi giorni con discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato, 100 giri: ogni operazione spostata su un altro titolo dell'universo, stesso giorno e stessi minuti, senza pausa, stesse
   spese; il criterio del punto 1 passa al massimo in 5 giri;
4. esame intero (`ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

2025-2026 (solo se passa tutto e il revisore dà PASS, stesso codice): rende più dello SPY degli stessi giorni con discesa peggiore non superiore.

## Cosa la fa fallire
Il guadagno sparisce con 0,20% di scarto; viene tutto da marzo 2020; il riconoscimento delle pause non coincide con l'elenco; troppo pochi eventi per
anno nell'universo liquido.

## Da sapere prima del paper
La regola del day trader da 25.000 $ è stata sostituita da FINRA dal 4 giugno 2026 (Regulatory Notice 26-10, con adeguamento dei broker fino al
20 ottobre 2027). Come la applica Alpaca a un conto da 10.000 $ **non è verificato**.

## Si consegna
Eventi per anno, controllo col punto 4 del segnale, tabella A/B/C contro SPY per anno, guadagno medio per operazione a 0,05%, 0,20% e 0,50%,
peso di marzo 2020, i quattro punti della lettura, `varianti.csv`, `AMBIGUITA.md`.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Il punto 1 del segnale, da solo, userebbe il futuro: il minimo di tutta la giornata può arrivare **dopo** la pausa, e un titolo fermato a -6% che poi risale resterebbe fuori. Correzione: una pausa conta solo se il
minimo toccato **prima della riapertura** è già almeno l'8% sotto la chiusura del giorno prima. Il minimo della giornata serve solo a scegliere cosa scaricare. Anche il controllo del punto 4 si fa con questo limite.
Le pause di tutto il mercato (marzo 2020) non sono pause del titolo: quei minuti si riconoscono perché si ferma anche lo SPY, e non contano.

## Regola nuova del proprietario (31/12/2026, scritta prima di ogni rendimento di questa prova)
«Per quanto riguarda gli anni metti per ora nessuno in perdita»: nell'esame intero dove è scritto «al massimo un anno in perdita» vale **nessun anno in perdita** (oltre gli interessi sui contanti, contato anche col guadagno composto).
`ricerca/giudizio.py` è già aggiornato. Nient'altro cambia.
