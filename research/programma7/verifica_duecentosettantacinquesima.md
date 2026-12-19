# Verifica della prova 275 (la tendenza di ogni moneta per G1) — 19 dicembre 2026

Modalità verifica: nessun risultato di variante calcolato. Letti: `DUECENTOSETTANTACINQUESIMA.md` (commit 9d99e14, committato),
`DUECENTOSETTANTAQUATTRESIMA.md`, punti 1-15 della 257, `duecentocinquantasettesima.py` (`contesto`, `periodi_G`, `simula`),
`quarantacinquesima.py` (`pesi_banda_tendenza`), `ventiquattresima.py` (`pesi_banda`), `sesta.funding_7`, `ottava.sigma_30`,
`seconda.rendimenti`. Controlli sui dati dello sviluppo (solo con script, solo conteggi, nessun rendimento) con `contesto()` della 257.

## Cosa regge senza interpretazioni
* **Allineamento**: nel motore il giorno k ha indice `i = giorno − t0` (primo giorno i = 369, quindi 369 giorni di storia: bastano per la
  media dei 50). `sigma_30` usa le righe `< i`, `funding_7` le righe `i-7..i-1`; `R[i]` va dall'apertura di i all'apertura di i+1.
  Quindi `C[i-1]` (chiusura giornaliera del giorno prima = 00:00 di k) è corretto e nessuna tendenza usa il giorno k.
* **Il filtro «meno di 5» non si confonde con la regola di G1**: `pesi_banda` azzera tutto se l'universo del giorno ha meno di 20 monete
  (`MIN_MONETE`). Nella G1 al 300% del periodo i lati non scendono mai sotto 6 (comprati) e 5 (venduti), mediana 27-28: la soglia di 5 si
  attiva solo dopo il filtro.
* Il motore, il taglio al 29 dicembre 2024 (1456 giorni) e il controllo contro `base_G1.csv.gz` sono chiari (finale della base: ×17,096).

## Ambiguità, con proposta di chiusura

**1. Che cosa è lo «stato» della banda nei modi s e m.** `pesi_banda_tendenza` (45) mette la tendenza dentro l'insieme `lunghi/corti`
che passa al giorno dopo; per s e m le regole dicono «la banda decide chi è candidato, la tendenza chi resta», ma non dicono se la
moneta tolta resta nello stato.
*Proposta*: in s e m lo stato è **la banda pura di G1** (identico al `pesi_banda` della 257, senza tendenze); il filtro agisce solo sui
pesi del giorno, mai sullo stato. Una moneta tolta oggi, se domani è ancora nella banda del 40% e la tendenza torna d'accordo, rientra
subito (e paga la spesa). Solo in e lo stato porta il filtro, esattamente come nella 45 (entra solo con tendenza d'accordo; resta con la
banda).

**2. Modo e e la regola dei 5 sullo stato.** Nella 45 non c'è eccezione. Con l'eccezione «meno di 5» bisogna dire cosa entra nello stato.
*Proposta*: per ogni lato e giorno si calcola prima lo stato con le entrate filtrate; se il lato ha **meno di 5 monete nello stato**,
quel giorno e per quel lato le entrate si fanno senza filtro (lo stato di quel lato di quel giorno = quello di G1 con le entrate non
filtrate, partendo dallo stato di ieri). Lo stato così ottenuto passa a domani. I due lati sono indipendenti.

**3. Il conteggio «meno di 5 monete» in s, m, e.**
* s: si contano le monete del lato che **restano** dopo il filtro (peso pieno); <5 → il lato torna come G1 quel giorno.
* m: nessuna moneta esce, quindi il conteggio sulle monete presenti non scatterebbe mai. *Proposta*: si contano le monete **d'accordo con
  la tendenza** (peso pieno); se sono <5 il lato torna come G1 quel giorno (niente dimezzamento).
* e: vedi punto 2. Il conteggio è fatto dopo il filtro, non prima.
Se il lato di G1 ha già meno di 5 monete il filtro non si applica (coerente).

**4. Rifare i pesi nel modo m.** «La moneta contro la tendenza tiene metà del suo peso» è ambiguo se prima o dopo la normalizzazione.
*Proposta*: coefficiente 1 per le d'accordo e 0,5 per le contro, moltiplicato per l'inverso della volatilità, **poi** somma 1 per lato
(`w_j = f_j/σ_j / Σ f/σ`). Dopo la normalizzazione una moneta contro vale quindi meno di metà del peso di G1 se altre sono d'accordo, e
se tutte sono contro il lato è uguale a G1. Stessa normalizzazione in s (f = 0 per le tolte).

**5. Tendenza «non calcolabile» e valori speciali.** Nei dati: monete-giorno nei lati 75.370; con almeno un NaN nella finestra T1 728,
T2 224, T3 1.560, T4 85 (monete giovani o giorni mancanti); 67 monete-giorno nei lati hanno `C[i-1]` NaN. Segno esattamente 0: 229
casi in T4 (chiusura uguale).
*Proposta*: la tendenza non è calcolabile se **uno qualunque** dei valori di `C` nella finestra (per T1 `C[i-20..i-1]`, T2 `C[i-1]` e
`C[i-8]`, T3 `C[i-50..i-1]`, T4 `C[i-1]` e `C[i-2]`) non è finito (come `rolling(…, min_periods=finestra)` della 45), o se il
denominatore è ≤ 0 → «d'accordo» con entrambi i lati. Segno 0 → «d'accordo» con entrambi i lati. Attenzione: è il **contrario** della 45
(lì `nan_to_num(sign(NaN)) = 0` e `0 > 0` falso impediva l'entrata); va scritto che qui si cambia di proposito. Una moneta con `C[i-1]`
NaN ma peso in G1 resta con il suo peso.

**6. Come contare le «monete tolte».** Non definito (in e lo stato diverge da G1, in m nessuna esce).
*Proposta*: per lato e giorno, **tolte** = numero di monete con peso ≠ 0 nel G1 senza filtro dello stesso giorno e peso = 0 nella
variante; **dimezzate** (solo m) = numero di monete con peso ridotto dal fattore 0,5 (si scrivono a parte, non si sommano alle tolte).
Si scrive la media su **tutti** i 1456 giorni (compresi quelli in cui il filtro non si applica per la regola dei 5, contati 0) e,
accanto, il numero di giorni-lato in cui la regola dei 5 ha spento il filtro. Per la scelta a parità del 2021 «toglie meno monete» =
somma delle due medie (comprati + venduti) di tolte, con le dimezzate contate 0,5, sui giorni del 2021.

**7. «Quanto pesano nelle perdite di G1».** Non definito (quali giorni, quale peso, quale misura).
*Proposta*: giorni = i giorni con `rendimento < 0` della serie G1 senza filtro (`base_G1.csv.gz`), su 2021-2024 e accanto sul solo
2022-2024. Per ogni lato L, giorno k e tendenza della variante: `c_L = Σ_{j nel lato L di G1} W1[k,j]·R[k,j]`, cioè il
contributo del solo prezzo (pesi senza il 300%, `R` = apertura-apertura), con W1 negativo per il lato venduto. Parte «contro» = somma sulle monete contro la tendenza (comprata con tendenza giù, venduta con tendenza su; le non
calcolabili contano come d'accordo). Si scrivono, per lato e per variante: (a) `Σ contro` e (b) `Σ tutto il lato` sui giorni in perdita,
e il rapporto (a)/(b). Dice quanta parte della perdita viene dalle monete che il filtro toccherebbe, indipendentemente dal motore (usa i
pesi di G1, non quelli della variante).

**8. Quale ripartenza dopo lo stop e quali regole del motore.** La 275 dice «senza le regole di uscita della 257» e «deve ridare
`base_G1.csv.gz`», ma la 257 ha due ripartenze (158 e giusta) e il file non lo dichiara (finale ×17,096, diverso dal ×18,09 della
ripartenza 158).
*Proposta*: `regola=None, stop=True, restart="giusto"` (punti 13 e 15 della 257), 1456 giorni; il controllo passa se il finale del
senza-filtro è entro 0,1% da 17,096 e gli stop cadono negli stessi giorni; se non passa ci si ferma.

**9. Stop e giorni piatti nelle misure.** I punti 1-3 usano la serie dei giorni con anche i giorni fermi dopo lo stop (rendimento 0).
*Proposta*: stesse funzioni `metriche` della 257 per rendimento, Sharpe (365 giorni, tutti i 1456 giorni compresi quelli fermi), discesa
oraria (`Xh`); «giorno in perdita» = `rendimento < 0` stretto, «somma delle perdite» = somma aritmetica dei `rendimento` negativi del
2022-2024 (come nella 274). Il rendimento composto del 2022-2024 e dei singoli anni si ottiene componendo i `rendimento` giornalieri
della **stessa corsa continua** 2021-2024 (lo stato dello stop passa da un anno all'altro, non si riparte da 1 al 1° gennaio 2022). Gli
anni sono solari; il 2024 finisce il 29 dicembre; il 2021 parte il 4 gennaio.

**10. Scelta «a parità entro 0,1 punti».** Non si dice rispetto a cosa.
*Proposta*: si prende il rendimento composto del 2021 più alto; le varianti entro 0,1 punti **percentuali** di rendimento composto da
quella migliore sono «in parità»; fra queste vince quella con meno monete tolte (punto 6); se ancora pari, ordine T1,T2,T3,T4 e poi
e,s,m (si scrive). Con il 300% i rendimenti sono di centinaia di punti, la parità è praticamente impossibile ma la regola va fissata.

**11. L'esame in vigore e le «12 varianti nel conto».** *Proposta* (stessa forma di 257 riga 449 e 274): `ast.esame(nuove, cand)` con
`nuove` = le 12 serie **settimanali nette** (giorni composti da lunedì a lunedì, 208 settimane, come la 257 punto 12) con nome
`T<n>_<modo>_275`, e `cand` = la sola variante scelta. «Nessun anno negativo» sul 2021-2024 = anni solari della serie giornaliera
della variante scelta (con 2021 dal 4 gennaio e 2024 al 29 dicembre).

**12. Cosa c'è in «la differenza settimana per settimana contro G1».** *Proposta*: media delle differenze `netto_variante −
netto_G1` per settimana (stessa composizione lunedì-lunedì), t con le settimane efficaci come nella 274; periodi 2021-2024 e 2022-2024.

**13. Prove registrate e conto.** La riga di registro di ogni variante: id variante `T<n>_<modo>` (12 righe) più una riga
`G1_senza_filtro` come riferimento (come la 257), seme 0 (nessun caso). Il conto per l'esame è 12 varianti: la riga di riferimento non
conta. *Proposta*: scrivere così.

**14. Giorni in cui lo stato della banda si azzera** (universo del giorno <20 monete): non succede nei dati controllati (nessun giorno con
tutti i pesi a zero). Se succedesse, in tutte le varianti lo stato si azzera come in `pesi_banda`. Nessuna decisione necessaria, solo
nota.

## Nota di efficienza (non una ambiguità)
Con la proposta 1, per s e m i pesi dei 8 casi (4 tendenze × 2 modi) si ricavano dallo stato di G1 calcolato una volta; per e serve lo
stato proprio (4 corse). Il motore orario si lancia 12 volte più la base.
