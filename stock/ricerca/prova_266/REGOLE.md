# Prova 266: meno Borsa quando i settori si muovono tutti insieme, di più quando si slegano

Regole scritte il 31 dicembre 2026, prima di ogni calcolo (nessun segnale e nessun rendimento calcolato).

## Perché dovrebbe funzionare e fonte
Quando pochi fattori spiegano quasi tutti i movimenti dei settori, il mercato è «compatto»: una vendita si propaga ovunque, chi ha
limiti di rischio deve vendere insieme agli altri e le discese diventano grandi. Quando i settori vanno per conto loro il mercato è
più robusto. Fonte: Kritzman, Li, Page e Rigobon, «Principal Components as a Measure of Systemic Risk», Journal of Portfolio
Management, 2011 (SSRN 1633027): la quota di variabilità assorbita dalle prime componenti sale prima delle grandi discese.
Lo studio guarda il 1998-2010: il 2016-2024 è successivo ai dati degli autori.

Parente nel registro (solo il nome): 93 (componenti principali, ma per comprare e vendere singole azioni) e 117 (correlazione).
Domanda diversa: la compattezza dei settori decide quanta Borsa tenere.

## Dati
Chiusure corrette giornaliere di Yahoo dal 1° gennaio 2010 al 31 dicembre 2024, gratuite e raggiungibili (provate il 31 dicembre
2026 su KBE, OIH, IHI, PBJ, KIE, XES, KRE). SPY da `ricerca/dati/SPY.csv`. SSO per la leva (dividendi compresi). Contanti:
`ricerca/contanti.py`.

## Universo del segnale (fissato, 30 fondi di settore e di industria)
XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, SMH, IBB, XBI, KBE, KRE, KIE, XHB, ITB, XRT, XME, XOP, OIH, XES, ITA, IHI, IYT,
IGV, IYR, IYZ, PBJ, PHO. Un fondo senza la storia intera dal 2010 si esclude e si scrive quale, prima di ogni rendimento.

## Segnale
1. Ogni giorno t, matrice delle covarianze dei rendimenti giornalieri degli ultimi 500 giorni, con pesi esponenziali di dimezzamento
   250 giorni.
2. AR(t) = somma delle 6 autovalori più grandi (un quinto dei 30) diviso la somma di tutti (la traccia).
3. S(t) = (media di AR negli ultimi 15 giorni − media di AR negli ultimi 252) diviso lo scarto tipo di AR negli ultimi 252.
I parametri (500, 250, un quinto, 15 giorni, un anno, soglie ±1) vengono dallo studio, citati a memoria: il testo non è stato
riletto in questo giro (il PDF non si è aperto). Il ricercatore li ricontrolla se riesce; se differiscono si scrive in
`AMBIGUITA.md` e valgono quelli di questo file.
S(t) è noto dopo la chiusura di t.

## Entrata, uscita, quote
Quando lo stato cambia si opera all'apertura di t+1. Nessuna isteresi. Contanti al tasso dei contanti.

| Versione | S < −1 | −1 ≤ S ≤ +1 | S > +1 |
|---|---|---|---|
| **A (fissata)** | 50% SPY + 50% SSO (1,5 volte) | 100% SPY | tutto in contanti |
| B (lo studio, senza leva) | 100% SPY | 50% SPY, 50% contanti | contanti |
| C (difesa a metà) | 50% SPY + 50% SSO | 100% SPY | 50% SPY, 50% contanti |

La leva passa da SSO: nessun debito a margine. Conto di partenza 10.000 $.

## Spese
`stock/README.md`: commissione zero, tassa SEC e FINRA sulle vendite, scarto 0,02% per lato su SPY e SSO.

## Lettura scritta prima (versione A)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni 2016-2024 con discesa peggiore non superiore.
2. Due probabilità di battere lo SPY, tutte e due almeno 0,80: `confronto_spy.probabilita_di_battere_lo_spy` di
   `prova_001/esame.py`; e `esame.sconto.probabilita` sulla serie differenza (A meno SPY) con `sharpe_versioni=` le tre serie
   differenza e `n_versioni=3`.
3. Segnale rimescolato: 1.000 giri con la serie di S spostata in modo circolare di un numero a caso di giorni (almeno 252), stessa
   regola; il criterio 1 passa al massimo in 50 giri.
4. Esame intero (obbligatorio): `esame(x, confronto=spy, contanti=..., sharpe_versioni=<tre Sharpe>, n_versioni=3)` e
   `ricerca/giudizio.py`: al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80.
Se S è esattamente sulla soglia vale lo stato di mezzo. Si riportano tutte e tre le versioni e quanti giorni passano in ogni stato.

## 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice: rende più dello SPY con discesa non superiore.

## Cosa la farebbe fallire
Discese rapide senza preavviso (il segnale sale quando il crollo è già avvenuto) e rientro tardivo; studio noto da quindici anni;
30 fondi che si sovrappongono.
