# Verifica della prova 280 (il filtro di tendenza con cinque finestre fisse) — 19 dicembre 2026

Modalità verifica: nessun risultato di variante calcolato. Letti: `DUECENTOTTANTESIMA.md` (committato in fbcd6a4; il commit b2ff786 del brief è una fusione
successiva, il file è lo stesso), le sezioni «Chiuso prima del calcolo» di 275 e 278, `verifica_duecentosettantacinquesima.md`, `verifica_duecentosettantottesima.md`,
`duecentosettantacinquesima.py` (`tendenze`, `pesi_sm`, `contesto`), `duecentosettantottesima.py` (`tendenze278`, apertura di `main`).
Controlli sui dati dello sviluppo: solo conteggi di calcolabilità dei segni (nessun rendimento, nessuna variante), con `contesto()` della 275.

## Cosa regge senza interpretazioni
* Il filtro è T1_s della 275 con finestra diversa: stesso motore, stato della banda puro di G1/F5, il filtro tocca solo i pesi del giorno (275 punto 1).
* F5 decide il lunedì e si legge come nella 278 (righe prima del lunedì, tutte le 260 righe, misure sulle 208 settimane); G1 ogni giorno.
* Costi, stop, ripartenza «giusta», controllo contro `base_G1`/`base_F5` entro lo 0,1%: come 275 punto 8 e 278 punto 11.
* Il periodo è lo sviluppo (fino al 29 dicembre 2024, 1.456 giorni).

## Dati controllati (G1, monete-giorno nei lati: 75.370)
Finestre calcolabili su 5 (con la regola «tutti i valori della finestra finiti», come `rolling(w, min_periods=w)`): 5 → 73.810; 4 → 436; 3 → 396; 2 → 202;
1 → 224; 0 → 302 (comprese 67 con `C[i-1]` mancante). Con 4 calcolabili e 2 su / 2 giù: 17 casi; con 2 calcolabili e 1/1: 30. Segno esattamente 0 in
almeno una finestra calcolabile: 19. Per F5 il lunedì più vicino all'inizio è l'indice 5 (7 lunedì hanno la finestra dei 50 giorni non calcolabile).
Quindi i casi di finestre mancanti sono 1.560 su 75.370 (2%): piccoli ma non nulli, per questo vanno chiusi.

## Ambiguità, con proposta di chiusura

**1. Quando una finestra è «calcolabile».** *Proposta*: la finestra `w` (10, 15, 20, 30, 50) è calcolabile se tutti i valori `C[i-w..i-1]` sono finiti (equivale a
`rolling(w, min_periods=w)` più `C[i-1]` finito), come nella 275 punto 5. Le monete giovani hanno quindi la finestra dei 50 non calcolabile finché non hanno
50 chiusure di fila; un solo buco nella finestra la rende non calcolabile (un buco vecchio di 12 giorni fa saltare la 15 ma non la 10).
Segno esattamente 0 (19 casi, `C[i-1]` uguale alla media): la finestra **non conta** (esclusa dal denominatore di `q`, non dice né su né giù).
Questo è coerente con «d'accordo» della 275 per un segno 0, ma lo scrive di proposito.

**2. `q` quando le finestre calcolabili sono meno di 5.** Il testo dice «quota delle finestre calcolabili». *Proposta*: `n` = finestre calcolabili con segno non 0,
`q` = (finestre concordi con il lato) / `n`; lato comprato = concorde «su» (`C[i-1]` sopra la media), lato venduto = concorde «giù»; `n` = 0 → `q` = 1 (la moneta
non si filtra, come «d'accordo»). Con 5 finestre `q` vale 0, 0,2 … 1; con meno i valori sono altri (1/4, 1/3, 1/2…): è voluto, si scrive.

**3. La maggioranza «almeno 3 su 5» quando `n` < 5.** Il testo non dice la soglia con 4, 3, 2, 1 finestre. *Proposta*: la moneta resta (d'accordo) se `q` > 0,5
(con `n` = 5 è esattamente «almeno 3 su 5»; con 4 servono 3; con 3 servono 2; con 2 servono 2; con 1 serve 1); `n` = 0 resta; un pareggio (2 su 4, 1 su 2: 47
casi in G1) **non** è maggioranza e la moneta viene tolta. Alternativa scartata: soglia assoluta 3 (renderebbe «sempre tolte» le monete con 2 finestre
calcolabili d'accordo, cioè giovani).

**4. Peso graduato (MV-g): cosa si moltiplica e come si normalizza.** *Proposta*: `peso_j = (1/σ_j) · q_j`, poi somma 1 per lato (come il coefficiente `f` della 275
modo m, punto 4); nessun'altra funzione di `q`. Il filtro si applica a un lato un giorno solo se almeno una moneta ha `q` < 1 e la regola dei 5 (punto 5) è
rispettata; altrimenti il lato resta come in G1/F5 senza filtro. Il lato opposto è indipendente.

**5. La regola dei 5: quali monete si contano.** *Proposta*: **MV-m**: si contano le monete che restano (`q` > 0,5, peso pieno), come il modo «s» della 275 (punto 3);
**MV-g**: si contano le monete con `q` > 0 (hanno ancora un peso); non `q` = 1, perché con `q` = 1 il lato di 27 monete con 4 finestre su 5 d'accordo ma una
sola contro risulterebbe «sotto 5» e il filtro si spegnerebbe quasi sempre, rendendo MV-g un G1 senza filtro. Se il conteggio è < 5 (o il lato di G1 ha già < 5)
quel lato torna come senza filtro quel giorno. Si registra per variante il numero di giorni-lato spenti.
(Con `q` > 0 il denominatore della normalizzazione non è mai zero.)

**6. Che cosa si legge per F5.** La 280 dice «G1 e F5» ma la 278 aveva regole proprie. *Proposta*: per F5 le cinque tendenze si leggono ogni lunedì con
`C[idx-1]` (domenica) e finestre sulle righe prima del lunedì; il filtro tocca i pesi del lunedì che restano per tutta la settimana; si applica a tutte le
260 righe (anche alle 52 prima del 4 gennaio 2021, che portano lo stato e la prima settimana), misure sulle 208 settimane; come nella 278 punto 2. Le
«monete tolte» sono per settimana. Non servono i controlli degli indici negativi della 278 punto 3 (nessuna finestra delle cinque usa `C[idx-8]`; il lunedì
più vicino all'inizio è l'indice 5), ma `tendenze` deve usare le media mobili con `min_periods` (una finestra più lunga dei dati vale «non calcolabile», mai
una lettura in fondo all'array).

**7. Il cancello 0: come misurare «stesso stato».** Il testo dice «correlazione (quota di giorni-moneta con lo stesso stato)»: due misure diverse. *Proposta*: lo
stato di una moneta-giorno è «resta/tolta» (MV-m contro T1_s; T1_s = segno della finestra dei 20, non calcolabile o 0 = resta). Popolazione: le monete-giorno che
hanno un peso ≠ 0 nel G1 (o nel F5) senza filtro, per lato (G1: 75.370 su tutti i giorni; F5: le monete-settimana delle 208 settimane). Misura ufficiale =
quota di monete-giorno con lo stesso stato; si scrive accanto il coefficiente phi e la quota di monete tolte da MV-m e da T1_s. La soglia 0,95 si legge **per
strategia** (G1 e F5 separate; se una sola supera, si scrive solo per quella). Il cancello non ferma niente: le 4 varianti si misurano comunque. Per MV-g non
c'è «stato» binario: si riporta solo la media della differenza `q` − (T1_s ∈ {0,1}) e basta.

**8. L'esame: 4 varianti e le 5 finestre singole.** *Proposta*: le 5 finestre singole × 2 strategie (10 corse del motore, sempre con la regola dei 5 e il modo
«sempre» della 275) **non entrano** nel conto delle varianti né fra le «nuove» di `asticella.esame`: sono «solo da mostrare», registrate in
`research/trials/duecentottantesima.csv` con id `mostra_G1_f10` … `mostra_F5_f50` e esito «solo da mostrare», non contate in N (che resta 4). La finestra 20 di
ciascuna strategia deve ridare T1_s della 275 (G1) e della 278 (F5) entro lo 0,1% del capitale finale (controllo, come 275 punto 8): si ferma se non regge.
Le serie delle 10 si scrivono in una sottocartella `risultati_duecentottantesima/solo_mostra/` con un nome fuori dallo schema `giorni_*.csv.gz`, altrimenti
`tests/test_asticella_mazzo.py` le vorrebbe nel mazzo (domanda alla sessione principale al punto 11).

**9. Chi è «candidata» nell'esame.** Il testo dice «tutte le varianti nel conto» e «nessuna scelta sul 2021: le 4 si misurano tutte». *Proposta*: una sola chiamata
`ast.esame(nuove, cand)` con `nuove` = le 4 serie settimanali nette (lunedì-lunedì, 208 settimane; nomi `MV_m_G1_280`, `MV_g_G1_280`, `MV_m_F5_280`, `MV_g_F5_280`)
e `cand` = **tutte e 4**; ogni variante ha il suo esito `in_vigore` e i suoi 5 punti contro la **propria** base (G1 o F5), sul 2022-2024 con la stessa corsa
continua (come 278 punto 14). Il punto 5 è «`in_vigore` di quella variante e nessun anno negativo». Nessuna variante «vince»: il rapporto le riporta tutte e 4.

**10. Il criterio di robustezza: «vantaggio», «70%» e «peggiore».** *Proposta*: vantaggio = rendimento composto 2022-2024 della variante meno quello della base
(punti percentuali, stessa corsa continua). Per ognuna delle 4 varianti e **per strategia**, MV è «più robusta» se (a) vantaggio(MV) ≥ 0,70 × vantaggio(T1_s della
stessa strategia) e (b) vantaggio(MV) ≥ il più basso dei vantaggi delle 5 finestre singole della stessa strategia (la 20 è una delle cinque, quindi la
peggiore è ≤ T1_s). Se il vantaggio di T1_s è ≤ 0 il criterio (a) non è definito: si scrive «non applicabile» e la robustezza non si dichiara. Si riporta la
tabella dei 5 vantaggi singoli, il minimo e il massimo. Nessun'aggregazione fra G1 e F5: due esiti per tipo (m, g). Questo esito non entra nei 5 punti dell'esame.

**11. Famiglia e mazzo dell'esame.** «Famiglia della 275, N non cresce per la famiglia, cresce per le varianti.» *Proposta* (come 278 punto 1 «Chiuso»): le serie
della 275 (12) e della 278 (24) sono già nel mazzo e non si rimettono fra le «nuove»; le nuove sono le 4 della 280. *Domanda alla sessione principale*: il mazzo
di `asticella` (docstring: «prove fino alla 48 più le sole serie passate in `nuove`», righe 222-224) contiene davvero le serie della 275 e 278? Se non le contiene,
il conto delle famiglie è diverso da quello scritto. Va confermato prima del calcolo.

**12. Le misure per variante.** Le cinque misure e il rapporto elencano «rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte». *Proposta*: le
stesse funzioni `metriche` della 257 (Sharpe su 365 giorni, tutti i 1.456 giorni, discesa dalle chiusure orarie); «settimane migliori tolte» = il composto senza le 5
e senza le 10 migliori settimane (come nella 274/275, da leggere nel codice: se non c'è, si scrive N = 5 e 10); il confronto con T1_s è accanto, senza peso (anche
la sua differenza settimana per settimana contro la base).

**13. Registro e conto.** Righe di `research/trials/duecentottantesima.csv`: 4 varianti (`MV_m_G1`, `MV_g_G1`, `MV_m_F5`, `MV_g_F5`), le 2 basi (riferimento), le 2 righe
di controllo contro la 257 e il controllo di T1_s (finestra 20 = 275/278), le 10 «mostra_*»; seme 0; scala di tempo «giornaliera con candele a 1 ora» (G1) e
«settimanale con candele a 1 ora» (F5). Il conto N: +4.

**14. Il tempo di calcolo.** Corse del motore orario: 2 basi + 4 varianti + 10 singole = 16 (la 275 ha fatto 13 corse in 313 secondi per G1; F5 più lenta, la 278
ha richiesto 15-25 minuti per 26 corse). *Stima*: 10-15 minuti in totale, oltre i 10 minuti di una chiamata in primo piano. *Proposta*: lancio in background con log
su file, registro scritto a ogni variante finita, nessun rilancio automatico.

**15. Periodo chiuso.** Nessuna apertura nel compito: il testo lo rimanda al proprietario («seconda apertura»). *Proposta*: nessuna lettura di `pannello_aperto`/
`ore_aperte`; il programma usa solo `vault.pannello_sviluppo` e `vault.ore_sviluppo`. Se il proprietario vorrà aprirlo, sarà una prova separata con le sue regole.

## Nota di efficienza (non una ambiguità)
Con lo stato puro di G1/F5 per MV-m, MV-g e le 5 singole, i pesi si ricavano da `W1`/`W5` calcolati una volta; le tendenze delle cinque finestre si calcolano una sola volta.
