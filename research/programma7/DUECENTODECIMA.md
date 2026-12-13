# Prova 210 (TS) — le monete forti senza la folla del funding, solo in acquisto, a settimana

Regole di strategy-scout del 12 dicembre 2026 (giro delle 20:17, priorità del proprietario: strategie per i rialzi con un motivo proprio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie per quando il mercato sale, con un motivo proprio), **scritte prima di ogni calcolo**. Numero provvisorio 210.
Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Formato come la 207 (di cui questa è la correzione: stesso lato lungo, ma con la folla tolta).

## Il perché
* **Fatto misurato oggi**: F5 rende poco quando Bitcoin sale; la 207 (monete forti, solo acquisto) è in coda e può sovrapporsi alla 184 A.
* **Chi perde dall'altra parte**: nei rialzi le monete forti si riempiono di posizioni lunghe con leva; chi sta lungo **paga il funding** e, quando la moneta gira, viene liquidato e vende a forza (cascata). Fra le monete forti, quelle con funding alto sono la folla appesantita (rischio di cascata e costo di tenuta),
  quelle con funding basso hanno salito con meno leva: il rialzo poggia su acquisti veri a pronti e dura di più. La regola prende la forza **solo dove la folla non c'è**, e il guadagno, se c'è, viene dal funding che non si paga e dalle cascate che non si subiscono, non dal rialzo medio.
* **Fonti** (riassunti da riverificare sui testi; i fattori su dati vecchi spesso non reggono): Liu, Tsyvinski e Wu, «Common Risk Factors in Cryptocurrency», Journal of Finance 77(2), 2022 (momento a 1-4 settimane); Koijen, Moskowitz, Pedersen e Vrugt, «Carry», Journal of Financial Economics 2018 (momento e carry insieme);
  Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087, 2022-2025 (il funding alto segna la posizione affollata e prevede rendimenti più bassi); Cooper, Gutierrez e Hameed, JF 2004 (il momento rende dopo i rialzi). Nessun video con regole verificabili (ricerche del 12 dicembre).
* **Non è già provata** (`--cerca momento`, `Koijen`, `Schmeling`, `funding`): la 207 sceglie con il solo prezzo; F5 con il solo funding (long-short, tutte le monete); G11 e 185 sono funding più interesse aperto, long-short; qui è **lungo solo, con un filtro doppio** (forza del prezzo e funding sotto la mediana dei forti).
  Il rischio di essere «il lato lungo di F5» o «207 con un filtro» è reale: lo misura il cancello 0.
* **Stima onesta (1.000 USDT)**: se riesce circa +9 punti l'anno sul conto; **probabilità 0,07** (il lato lungo di F5 è già nel conto; il filtro lascia circa 20 monete; il momento crypto è instabile); **a mercato fermo** la serie meno il rendimento medio di Bitcoin è l'unica parte che conta: se riesce +3 punti,
  probabilità 0,04. **Atteso circa 6 USDT.**

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 90 giorni di storia della moneta (gennaio 2021) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`): nessun uso, nemmeno guardare.
  Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice.

## Dati (nessuno nuovo)
Pannello `research.programma6.seconda.pannello()` (candele a 1 giorno, funding veri), universo di 100 monete del lunedì `ps["U"]`, volatilità a 30 giorni `ot.sigma_30`, motore della 174. F5: `risultati_centottantaseiesima/settimane_riferimento.csv.gz`; tendenza 184: `settimane_A.csv.gz`; serie della 207 se esiste.

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima. Moneta ammessa con almeno 90 giorni validi.
* **Forza**: rendimento composto degli ultimi 28 giorni; i **forti** sono il 40% più alto dell'universo del lunedì.
* **Folla**: media dei funding veri degli ultimi 7 giorni della moneta (tutte le regolazioni, in unità per giorno).
* **Lista**: fra i forti, la **metà con il funding più basso** (circa 20 monete). Se le monete della lista sono meno di 8, la parte resta in contanti quella settimana.
* **Interruttore R** (solo A): R = 1 se la chiusura di Bitcoin della domenica è sopra la media delle ultime 100 chiusure; con R = 0 tutto in contanti. **B non ha interruttore** (mostra se la regola vive da sola, anche nei ribassi).
Solo acquisto della lista, pesi inverso della volatilità a 30 giorni, **esposizione totale 100%**, tetto 25% a moneta, perpetui, quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero (il lungo paga il positivo e incassa il negativo), costi confermati: 0,05% a mercato, 0,02% a limite,
scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Nessun interesse sui contanti. Nessun'altra finestra (28, 7), nessun altro taglio (40%, metà), nessuna altra media.

## Le 2 varianti (fisse)
A con interruttore, B senza. Entrambe nel conto.

## Cancello 0 (descrittivo, senza guardare i rendimenti)
(1) Quota dei lunedì con R = 1; monete in lista per lunedì (mediana, minimo). (2) **Rispetto a F5 sullo stesso lato**: quota delle monete della lista che sono nel lato lungo di F5 (a caso circa 20%) e nel lato venduto di F5 (a caso circa 20%); correlazione per rango del segnale della lista (forza meno funding) con quello di F5 (−S7, più alto = lungo);
soglie scritte prima: sopra 50% sullo stesso lato lungo o correlazione per rango sopra 0,7 si scrive «è il lato lungo di F5». (3) **Rispetto alla 207 A**: correlazione settimanale delle serie nette; se sopra 0,85 la prova è la 207 con un altro nome: si scrive e si calcola lo stesso solo il test a mercato fermo. (4) Rispetto alla 184 A: stessa soglia.
Nota di limite: in conto le posizioni opposte sulla stessa moneta con F5 si compensano; nella serie sommata non si contano (si dice).

## La miscela (la cosa che si giudica)
Pesi fissi **75% F5, 25% TS**, ribilanciati ogni lunedì (serie = 0,75·F5 + 0,25·TS). Sensibilità descrittiva 10% e 40%.
Si misura contro F5 da sola sulle stesse settimane: composto l'anno, Sharpe su 52 settimane, discesa più grande, ogni anno 2021-2024, guadagno medio nelle settimane con Bitcoin sopra +5% e sotto −5%;
esame in vigore (`asticella.esame`) sulla serie di TS da sola **e** sulla miscela; correlazione con F5, con G1, con la 184 A e con la 207; Sharpe dopo F5; beta verso Bitcoin; conto senza la settimana migliore.
**Condizione per dire la miscela promettente** (tutte, scritta prima):
1. Sharpe della miscela almeno 0,10 sopra F5 da sola;
2. discesa più grande non più profonda di F5;
3. guadagno medio nelle settimane con Bitcoin sopra +5% sale rispetto a F5 da sola;
4. composto l'anno della miscela almeno l'80% di quello di F5;
5. correlazione di TS con F5 sotto 0,3 (se più negativa, si scrive: copre il lato venduto);
6. **a mercato fermo**: la serie TS − pos·m, dove pos = esposizione della settimana (1 se in posizione, 0 con R = 0 o lista corta) e m = rendimento medio settimanale del perpetuo di Bitcoin (netto di funding) su tutte le settimane dello sviluppo, ha media positiva e **t robusto (settimane efficaci) almeno 2**;
   in più, **solo per B**, descrittivo: la stessa serie nelle settimane con Bitcoin sotto la media dei 100 giorni;
7. la miscela resta sopra F5 per Sharpe senza la settimana migliore di TS;
8. **TS contro la 207 A** (non più bassa per Sharpe sulle stesse settimane, tolto il funding della moneta): se il filtro del funding non aggiunge nulla alla forza da sola, la prova è «207 con il filtro» e si scrive.

## Conto delle prove
Famiglia nuova («forza senza la folla del funding, solo acquisto»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentodecima.py`, `RISULTATI_DUECENTODECIMA.md`, `risultati_duecentodecima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`210: TS: le monete forti senza la folla del funding, solo acquisto, a settimana (Liu-Tsyvinski-Wu 2022, Koijen e altri 2018, Schmeling-Schrimpf-Todorov 2022): fra il 40% con più rendimento a 28 giorni, la metà con il funding a 7 giorni più basso; A con interruttore di Bitcoin sopra la media dei 100 giorni, B senza; miscela 75/25 con F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
