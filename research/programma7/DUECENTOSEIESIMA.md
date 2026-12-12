# Prova 206 (FR, numero provvisorio) — F5 con il lato venduto ridotto quando Bitcoin è in tendenza al rialzo (variante strutturale di F5)

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie per quando il mercato sale), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (richiesta del proprietario), **scritte prima di ogni calcolo**. Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor.
**È una variante strutturale di F5**, non una strategia nuova: sostituirebbe F5 solo se batte il riferimento; entra nel conto come famiglia di F5. Nota di onestà: sembra un freno sul lato venduto («lungo quando F5 perde»);
le note dello scout lo giudicavano vietato per G1 (`research/idee/LOG.md`); qui lo si prova perché il proprietario lo ha chiesto, a regole fisse, e **si dice tale**.

## Il perché
* **Fatto misurato oggi dalla sessione principale** (`settimane_F5.csv.gz`, 2020-2024): F5 +2,75% a settimana con Bitcoin sotto −5%, +0,51% con Bitcoin sopra +5%; 2020 (Bitcoin +349%) F5 −1%.
* **Ragionamento (chi perde dall'altra parte)**: F5 vende le monete con più funding, cioè dove la folla compra con leva. Nei ribassi quella folla è travolta e il lato venduto incassa; nei rialzi la folla
  ha ragione più a lungo e il lato venduto paga in prezzo. Il lato lungo (funding più basso) invece sale con il mercato. Ridurre il lato venduto quando la tendenza è al rialzo toglie la parte che soffre,
  e lascia il lato lungo che lavora.
* **Studio di sostegno (indiretto)**: Cooper, Gutierrez e Hameed, «Market States and Momentum», Journal of Finance 59(3), 2004: gli effetti di momento e di inversione dipendono dallo stato del mercato (dopo
  rialzi del mercato il momento è forte, dopo ribassi si inverte); da riverificare sul testo, conosciuto da riassunti. Non è uno studio sul funding.
* **Non è già provata** (`--cerca`): `regime`, `clima`, `beta`: l'idea 60 (prova 57-58-59 sul «clima» del mercato) regolava l'**esposizione totale**; F6 (42) la regola con l'agitazione; F5N (86) rende F5 neutra al mercato
  con i beta (scala i due lati ogni settimana: è un'altra cosa, toglie il beta sempre); nessuna riduce **solo il lato venduto** secondo la tendenza di Bitcoin. Il rischio di rifare la 86 con altri
  mezzi esiste: la differenza è che qui la scala dipende da un interruttore di tendenza e non dal beta stimato.
* **Stima onesta (1.000 USDT, F5 al 300%)**: se riesce, recupera una parte del ritardo di F5 nei rialzi: circa +15 punti l'anno; **probabilità 0,12** (il lato venduto guadagna anche nei rialzi di mercato quando le
  monete scelte sono pompate e poi crollano; la media a 100 giorni arriva tardi e il filtro può togliere guadagni nei rimbalzi dei ribassi; un solo regime in tre anni di rialzo vero). **Atteso circa 18 USDT.**
  Sostituisce F5, non si somma.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`): nessun uso. Lo apre una sola volta la
  sessione principale se passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura.

## Base: F5 com'è (riferimento, ricalcolato nello stesso giro)
Motore della 174 (`CENTOSETTANTAQUATTRESIMA.md`, «Il motore»), come nella 186: `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)`, `sig = ot.sigma_30(pan, lun)`,
`W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata nel 20%, uscita sotto il 40%, pesi inverso della volatilità, esposizione 200% (ogni lato 100%), quantità ferme dal lunedì
al lunedì, ordini limite come la 56, funding vero. Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## Il regime (fissato)
Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima: R = 1 se la chiusura giornaliera di Bitcoin della domenica è **sopra la media semplice delle ultime 100 chiusure giornaliere** (compresa quella della
domenica); altrimenti R = 0. Nessun'altra media, nessuna soglia.

## Le 2 varianti (fisse)
* **A**: con R = 1 i pesi del lato venduto sono **moltiplicati per 0,5** (il lato venduto vale il 50% del conto; il lato lungo resta al 100%); con R = 0 F5 identica.
* **B**: con R = 1 il lato venduto è **a zero** (solo il lato lungo di F5, 100% del conto); con R = 0 F5 identica.
La ripartenza e le uscite/entrate cambiano le quantità solo al lunedì (come F5): il costo del cambio di scala dei pesi si paga (limite a 0,02%, scarto come sopra). Nessuna regola di stop nuova (se la 174 ha lo stesso
stop sul conto, resta uguale e si scrive). Entrambe nel conto; nessuna scelta dal risultato.

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
Quota dei lunedì con R = 1 nel periodo di sviluppo e per anno (se sotto 20% o sopra 80% in totale, il regime non separa niente: si ferma e si scrive); numero di cambi di regime l'anno (se sopra 10, si scrive:
il costo dei cambi può dominare).

## Cosa si misura e come si giudica
La variante è F5 modificata, quindi **la miscela con F5 è la variante contro F5**: sulle stesse settimane, composto l'anno, Sharpe su 52 settimane, discesa più grande, ogni anno 2021-2024, guadagno medio nelle
settimane con Bitcoin sopra +5% e sotto −5%, guadagno medio nelle settimane con R = 1 e con R = 0, spese e funding l'anno, differenza settimana per settimana con F5 (t robusto), esame in vigore
(`asticella.esame`) con la probabilità di F5 da sola accanto, conto senza la settimana migliore.
**Condizione per dire la variante promettente** (tutte, scritta prima): (1) Sharpe di almeno 0,10 sopra quello di F5; (2) discesa più grande non più profonda; (3) guadagno nelle settimane con Bitcoin sopra +5% sale;
(4) il guadagno nelle settimane con Bitcoin sotto −5% non scende sotto il 70% di quello di F5; (5) composto l'anno non più basso del 90% di quello di F5; (6) la differenza con F5 resta positiva senza la settimana
migliore e in almeno 3 anni su 4.

## Conto delle prove
Famiglia di F5, 2 varianti: conto +2, N invariato (la sessione principale conferma).

## Cosa si consegna
`research/programma7/duecentoseiesima.py`, `RISULTATI_DUECENTOSEIESIMA.md`, `risultati_duecentoseiesima/` (settimane_riferimento, A, B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`206: FR: F5 con il lato venduto ridotto quando Bitcoin è sopra la media dei 100 giorni (variante strutturale; Cooper-Gutierrez-Hameed 2004 per lo stato del mercato): A lato venduto a metà, B lato venduto a zero; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
