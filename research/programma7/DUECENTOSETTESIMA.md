# Prova 207 (MF, numero provvisorio) — le monete forti nei mercati in salita, solo in acquisto, a settimana

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie per quando il mercato sale), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (richiesta del proprietario), **scritte prima di ogni calcolo**. Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor.
Formato come la 189 (strategia nuova) e come la 204 (giudizio sulla miscela con F5).

## Il perché
* **Fatto misurato oggi** (`settimane_F5.csv.gz`): F5 rende poco quando Bitcoin sale (+0,51% a settimana sopra +5%, contro +2,75% sotto −5%).
* **Studi**: Liu, Tsyvinski e Wu, «Common Risk Factors in Cryptocurrency», Journal of Finance 77(2), 2022: nelle crypto il momento (rendimento delle ultime 1-4 settimane) prevede il rendimento della settimana dopo,
  con la dimensione e il volume; Cooper, Gutierrez e Hameed, «Market States and Momentum», Journal of Finance 59(3), 2004: il momento rende dopo mercati in rialzo e si inverte dopo i ribassi; George e Hwang,
  «The 52-Week High and Momentum Investing», Journal of Finance 59(5), 2004: la vicinanza al massimo prevede meglio del momento semplice. Tutti da riverificare sui testi (riassunti); i fattori su dati vecchi spesso non reggono.
* **Video** (solo titoli, pagine non leggibili da qui, nessuna regola verificabile, nessun guadagno conta): «Momentum on Altcoins - The Best Way To Use Moving Averages In A Trading Strategy» (Coinrule, youtube.com/watch?v=5e6U1JnsI1c),
  «I Tested 8,080 Trend-Following Strategies. Only 10 Survived.» (youtube.com/watch?v=SWu3f6ie5S8: l'avviso è proprio sul peso del caso). Usati solo come spunto per l'interruttore sulla media mobile.
* **Ragionamento (chi perde dall'altra parte)**: nei rialzi le monete forti attirano compratori in ritardo che spingono ancora il prezzo (chi vende presto perde), ed è la stessa folla che F5 vende: il lato lungo qui
  lavora dove il lato venduto di F5 soffre. In un ribasso il momento si inverte, quindi si sta in contanti (interruttore sulla tendenza di Bitcoin).
* **Non è già provata** (`--cerca`): `momento`, `massimo`, `tendenza`, `rotazione`, `George`, `Liu`: X1 (49) è momento a 3 settimane **long-short**; CTREND (3, 10) è 28 indicatori long-short; EWIL (117) e MR (190)
  sono long-short; RA (127) è altcoin contro Bitcoin; la 184 A è tendenza con canali su 20 monete (già nella 204). Nessuna: long-only sulle 100 monete con ordine per momento o vicinanza al massimo e interruttore
  di Bitcoin. Il rischio di sovrapposizione con la 184 A è reale: lo misura il cancello 0.
* **Stima onesta (1.000 USDT)**: se riesce, circa +10 punti l'anno sul conto (parte di 25% di conto in un lungo che nei rialzi fa molto); **probabilità 0,10** (X1 e CTREND long-short non hanno retto sulle 100 monete; il momento
  crypto è instabile; il solo lungo ha la volatilità delle altcoin, discesa grande; la 184 A, simile, ha t robusto 0,88). **Atteso circa 10 USDT.** Si somma a F5 se la correlazione è bassa.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 90 giorni di storia della moneta (gennaio 2021) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`): nessun uso,
  nemmeno guardare. Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice.

## Dati (nessuno nuovo)
Pannello `research.programma6.seconda.pannello()` (candele a 1 giorno, funding veri), universo di 100 monete del lunedì `ps["U"]`, volatilità a 30 giorni `ot.sigma_30`, motore della 174 per settimane e spese.
F5: `risultati_centottantaseiesima/settimane_riferimento.csv.gz`; tendenza 184: `risultati_centottantaquattresima/settimane_A.csv.gz`.

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima. Moneta ammessa con almeno 90 giorni validi.
* **Interruttore R**: R = 1 se la chiusura di Bitcoin della domenica è sopra la media semplice delle ultime 100 chiusure; altrimenti R = 0 e tutto in contanti.
* **A — momento a 28 giorni**: rendimento composto degli ultimi 28 giorni (chiusura della domenica su chiusura di 28 giorni prima). Più alto = meglio.
* **B — vicinanza al massimo (George-Hwang)**: chiusura della domenica divisa per il massimo delle chiusure degli ultimi 90 giorni. Più alto = meglio.
Con R = 1: **solo acquisto** del 20% più alto (entrata nel 20%, uscita sotto il 40%, come F5), pesi inverso della volatilità a 30 giorni, **esposizione totale 100%** (nessuna leva), perpetui, quantità ferme dal lunedì al
lunedì, ordini limite come la 56, funding vero (il lungo paga il funding positivo). Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Tetto 25% a moneta. Nessun interesse sui contanti.
Nessun'altra finestra (7, 14, 56), nessun altro quinto, nessuna media diversa da 100.

## Le 2 varianti (fisse)
A e B come sopra. Entrambe nel conto.

## Cancello 0 (descrittivo, senza guardare i rendimenti)
(1) Quota dei lunedì con R = 1 (stessa del cancello 0 della 206); monete per lunedì con il segnale. (2) **Rispetto a F5 sullo stesso lato**: quota delle monete della lista di MF che sono nel lato lungo di F5 (a caso circa 20%) e nel lato
venduto di F5 (a caso circa 20%); correlazione per rango del segnale con quello di F5 (−S7, più alto = lungo): soglie scritte prima, un valore sotto −0,3 si scrive «è il contrario di F5» (come la 193): atteso negativo, perché le
monete forti hanno funding alto; è voluto. (3) **Rispetto alla 184 A**: correlazione settimanale delle due serie nette; se sopra 0,85 la prova è la 184 A con un altro nome: si ferma e si scrive (la 204 ha già quella tendenza).
Nota di limite: in conto le posizioni opposte sulla stessa moneta (lungo qui, venduto in F5) si compensano e risparmiano spese e funding; nella serie sommata non si contano (si dice).

## La miscela (la cosa che si giudica)
Pesi fissi **75% F5, 25% MF**, ribilanciati ogni lunedì (serie = 0,75·F5 + 0,25·MF; il riporto ai pesi non costa nella serie, come nella 204). Sensibilità descrittiva 10% e 40% (non per il giudizio).
Si misura contro F5 da sola sulle stesse settimane: composto l'anno, Sharpe su 52 settimane, discesa più grande, ogni anno 2021-2024, guadagno medio nelle settimane con Bitcoin sopra +5% e sotto −5%; esame in vigore
(`asticella.esame`) sulla serie di MF da sola **e** sulla miscela; correlazione con F5, con G1 e con la 184 A; Sharpe dopo F5 (come la 180); beta verso Bitcoin del netto; conto senza la settimana migliore.
**Condizione per dire la miscela promettente** (tutte, scritta prima): (1) Sharpe della miscela almeno 0,10 sopra F5 da sola; (2) discesa più grande non più profonda; (3) guadagno nelle settimane con Bitcoin sopra +5% sale;
(4) composto l'anno almeno l'80% di quello di F5; (5) la correlazione di MF con la 184 A sotto 0,85 e quella con F5 sotto 0,3 (se è fortemente negativa si scrive, ed è il lato venduto di F5 che si copre: non è un difetto);
(6) la miscela resta sopra F5 per Sharpe senza la settimana migliore di MF.

## Conto delle prove
Famiglia nuova («momento solo acquisto con interruttore»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentosettesima.py`, `RISULTATI_DUECENTOSETTESIMA.md`, `risultati_duecentosettesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`207: MF: le monete forti nei mercati in salita, solo acquisto, a settimana (Liu-Tsyvinski-Wu 2022, Cooper-Gutierrez-Hameed 2004, George-Hwang 2004): A momento a 28 giorni, B vicinanza al massimo a 90; interruttore Bitcoin sopra la media dei 100 giorni; miscela 75/25 con F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
