# Prova 75: lo SPY secondo la direzione della politica della Fed (tassi in rialzo = fuori), poche decisioni l'anno (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Gli studi sul rapporto fra politica monetaria e rendimenti delle azioni trovano rendimenti più alti quando la Fed allenta e più bassi quando stringe, e l'effetto è sull'intero mercato per mesi, non su un giorno: Jensen e Johnson 1995, «Discount rate changes and security returns in the U.S., 1962-1991», *Journal of Banking and Finance* 19; Jensen, Mercer e Johnson 1996, «Business conditions, monetary policy, and expected security returns», *Journal of Financial Economics* 40; Conover, Jensen, Johnson e Mercer 2005, «Is Fed policy still relevant for investors?», *Financial Analysts Journal* 61 (da ricontrollare, non lette per intero; gli studi sono su dati vecchi e spesso non reggono più: per questo si prova). **Chi perde**: chi tiene azioni mentre il costo del denaro sale e i margini dei finanziatori a leva si stringono; chi compra «la Fed non può farmi male». Rotazione bassissima (1-3 cambi l'anno), guadagno per cambio grande (mesi di mercato fuori o dentro): il tipo di strategia che il 2018 e il 2022 premiano se regge.
**Cercato nel registro** (Fed, tassi, 17, 53, regime): la 17 è il giorno prima dell'annuncio (evento di un giorno), la 53 la liquidità (bilancio) della Fed; **nessuna prova usa la direzione dei tassi della Fed come regime**. Famiglia nuova **«regime dei tassi della Fed»**; N = 6 + 2 (famiglie vicine 17 e 53, una ciascuna) = **8**, da confermare con `asticella`.
**Rischio dichiarato**: il 2023 (rialzi fino a luglio, SPY +26%) e il 2018 (rialzi, SPY −4,6%): la regola sta fuori nel 2023 e perde; il 2020 la regola è dentro dopo i tagli di marzo solo con ritardo. Il test deve dirlo, non lo si decide prima.
Stima nostra: 2-4 punti l'anno oltre lo SPY a rischio minore, probabilità 0,10; guadagno atteso circa 0,4 (non è una misura).

## Dato (verificato il 16 dicembre 2026, una richiesta per serie, nessun rendimento calcolato)
FRED (curl, 2006-2024, risposta 200): `DFF` (tasso effettivo dei fondi federali, 6.940 righe giornaliere, dal 1° gennaio 2006), `DTB3` (contanti), `DGS10` (4.956). SPY da `dati/SPY.csv`; IEF (obbligazioni 7-10 anni) da Yahoo («Mozilla/5.0», 4.529 righe dal 3/1/2007, risposta 200, per la sola variante 4). Nessun dato dal 2025. Il valore di `DFF` di un giorno si conosce il giorno dopo: **la decisione usa il valore del giorno di borsa prima**. Il tasso effettivo non viene rivisto; i giorni del tasso a 0-0,25% (2009-2015, 2020-2021) danno `E` quasi nullo: non è un errore.

## Segnale (ultimo giorno di borsa di ogni mese `t`; ordine all'apertura di `t+1`)
`D(L)` = `DFF` media degli ultimi 21 giorni di borsa fino a `t − 1` meno la `DFF` media dei 21 giorni che finiscono `L` giorni prima, in punti percentuali. Regime **rialzo** se `D(L) > +0,10`; **non rialzo** altrimenti (allentamento o fermo).
Si tiene lo SPY (100%) quando il regime è «non rialzo», **contanti** (DTB3) quando è «rialzo».

## Costi
Commissione 0,05% per lato e scarto 0,02% sullo SPY (valori del brief); nella variante 3 prestito DFF + 1,0% l'anno sulla quota sopra 100%. Dividendi dello SPY a favore quando è in conto.

## Varianti (6, tutte e sole queste)
1. **Base**: `L` = 126 giorni, soglia +0,10, SPY o contanti.
2. **Orizzonte corto**: come la 1 con `L` = 63.
3. **Tre quote e leva**: `L` = 126; quota SPY 1,5 se `D ≤ −0,25` (tagli), 1,0 se `−0,25 < D ≤ +0,25`, 0,5 se `D > +0,25` (rialzi), il resto in contanti; la quota sopra 1 paga DFF+1%.
4. **Fuori in obbligazioni**: come la 1 ma nel regime «rialzo» si tiene IEF invece dei contanti (misura se il rifugio aiuta; atteso: no, nel 2022 IEF cala).
5. **Media di tre orizzonti**: quota SPY = quota dei tre segni «non rialzo» a `L` = 63, 126 e 252 giorni (0, 1/3, 2/3, 1).
6. **Controllo «tenere lo stesso titolo»** (placebo): come la 1 con il regime **sfasato di 252 giorni** (si usa la decisione di un anno prima): se anche lui regge, l'effetto è fortuna o è la media del periodo.
Perché 6: base (1), orizzonte (2), quote e leva (3), rifugio (4), tre orizzonti (5), placebo (6). Nessuna soglia decisa dopo.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`** contro lo SPY: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** almeno 0,80 (accanto, senza giudicare, N = 6 e N = 75), batte lo SPY con probabilità almeno 0,80 **oppure** guadagno per unità di rischio sopra lo SPY **e** discesa massima almeno 8 punti più bassa; **regola delle compagne**: gli anni negativi sono ammessi solo se la strategia perde meno dello SPY (2018, 2022); ogni altro anno positivo; batte il placebo 6 con probabilità almeno 0,80.
Accanto, senza giudicare: **2018, 2020, 2021, 2022, 2023** per mese, numero di cambi l'anno, tenuta media e guadagno medio per cambio (rispetto allo SPY), quota di giorni fuori, risultato con orizzonti 84 e 168 giorni (sensibilità, non giudicata), colonna 2008-2015.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py` (FRED DFF, DTB3, DGS10; Yahoo IEF), `prova.py`, `RISULTATI.md` (al massimo 25 righe), `varianti.csv` (6 righe), `risultati/regime.csv` (data, `D`, regime), test: il valore FRED usato è quello del giorno prima; ordine all'apertura del giorno dopo; soglia sul lato giusto; il placebo usa un regime di 252 giorni prima; la leva paga DFF+1% solo sopra 1.

## Nota della sessione principale (16 dicembre 2026, prima del calcolo)
Decide l'esame comune (`prova_001/esame.py` con `contanti=`), compresa la regola «ogni anno positivo» di REGOLE_COMUNI.md. Ogni lettura
più larga scritta sopra sugli anni negativi (per esempio «ammessi se si perde meno dello SPY o del controllo») si calcola e si scrive
accanto, ma non decide l'esito finché il proprietario non la approva.
