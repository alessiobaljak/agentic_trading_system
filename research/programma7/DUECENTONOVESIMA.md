# Prova 209 (VG) — Bitcoin ed Ether tenuti in acquisto con la quantità decisa dalla volatilità, a settimana

Regole di strategy-scout del 12 dicembre 2026 (giro delle 20:17, priorità del proprietario: strategie per i rialzi con un motivo proprio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout del 12 dicembre 2026 (sera, richiesta del proprietario: strategie per quando il mercato sale, con un motivo proprio), **scritte prima di ogni calcolo**. Numero provvisorio 209.
Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Formato come la 207.

## Il perché
* **Idea del proprietario (12 dicembre)**: «la volatilità che scende nei rialzi»; nelle crypto i rialzi lenti hanno volatilità bassa, i crolli volatilità alta. Una parte lunga che **compra di più quando la volatilità è bassa** è lunga soprattutto nei rialzi, senza guardare il prezzo.
* **Studio**: Moreira e Muir, «Volatility-Managed Portfolios», Journal of Finance 72(4), 2017 (l'esposizione inversamente proporzionale alla varianza recente alza lo Sharpe di fattori e mercato; riassunto, da riverificare sul testo); articoli su Bitcoin con lo stesso metodo esistono ma non sono verificati da qui.
  I fattori su dati vecchi spesso non reggono. Già usato qui solo su F5 (prova 42, esposizione secondo l'agitazione) e su G1 (prova 173): **mai come parte lunga da sola**.
* **Chi perde dall'altra parte**: chi tiene la stessa quantità sempre (e chi ha la leva fissa) subisce i crolli a volatilità alta con la stessa dimensione dei rialzi a volatilità bassa; la volatilità alta dura (persistente) mentre il rendimento atteso non sale con lei: la quantità ridotta evita di pagare il rischio senza premio.
* **Non è già provata** (`--cerca volatilit`, `Moreira`, `target`): 42 e 173 sono su F5 e G1; 184 A è tendenza con pesi di volatilità su 20 monete ma sceglie con il prezzo; qui **nessun segnale di direzione**: solo la quantità.
* **Stima onesta (1.000 USDT)**: se riesce circa +6 punti l'anno sul conto (la parte vale il 25%, guadagno di Sharpe da quantità variabile di circa 0,2-0,3 su un lungo con rendimento medio alto in 2021-2024); **probabilità 0,12 per la miscela, 0,05 per il guadagno a mercato fermo** (il vantaggio
  di Moreira-Muir è spesso piccolo dopo i costi, e qui compra più quantità in calma, cioè nei rialzi: parte del guadagno è il rialzo di Bitcoin). **Atteso circa 7 USDT.**

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì di gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024** (per la mediana serve la storia da gennaio 2019: `ps` ha i dati dal 2019-2020, altrimenti la mediana parte dalla storia disponibile con almeno 180 giorni). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`): nessun uso,
  nemmeno guardare. Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice.

## Dati (nessuno nuovo)
Pannello `research.programma6.seconda.pannello()` (candele a 1 giorno e funding veri di BTCUSDT e ETHUSDT), motore della 174 per settimane e spese. F5: `risultati_centottantaseiesima/settimane_riferimento.csv.gz`; tendenza 184: `risultati_centottantaquattresima/settimane_A.csv.gz`; serie 205 B se esiste.

## Il segnale (fissato)
Ogni lunedì 00:00 UTC, con i dati fino alla domenica prima. Il paniere è **50% Bitcoin e 50% Ether per valore** ribilanciato ogni lunedì (perpetui BTCUSDT e ETHUSDT).
* σ = deviazione standard dei rendimenti giornalieri del paniere (ribilanciato ogni giorno 50/50) nella finestra, per √365.
* **A**: finestra 30 giorni. **B**: finestra 7 giorni (più rapida).
* Soglia: **S = mediana di σ su tutta la storia fino alla domenica** (finestra che si allunga, nessun dato futuro; almeno 180 giorni di storia).
* **Esposizione e = min(1, S/σ), con minimo 0,25**: nessuna leva (al massimo 100% della parte); quando σ è sotto la mediana si è al massimo, sopra si riduce. Il resto contanti (rendimento 0).
Quantità ferme dal lunedì al lunedì; se e cambia meno di 0,10 rispetto alla settimana prima non si tocca la quantità (meno spese). Ordini limite come la 56, funding vero (il lungo paga il funding positivo), costi confermati 0,05% a mercato, 0,02% a limite,
scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Nessun interesse sui contanti. Nessun'altra finestra, nessun'altra soglia, nessun segnale di direzione.

## Le 2 varianti (fisse)
A e B come sopra. Entrambe nel conto.

## Cancello 0 (descrittivo, senza guardare i rendimenti)
(1) Esposizione media e quota delle settimane con e = 1 e con e minima, per anno (se e è quasi sempre 1 o quasi sempre minima, la regola non fa nulla: si scrive). (2) Correlazione per rango fra e e la tendenza di Bitcoin (chiusura sopra la media dei 100 giorni) e quota di settimane in comune con la 205 B:
se sopra 90% la prova è «Bitcoin sopra la media» con un altro nome e si calcola lo stesso solo il test a mercato fermo. (3) Correlazione settimanale con F5, descrittiva.

## La miscela (la cosa che si giudica)
Pesi fissi **75% F5, 25% VG**, ribilanciati ogni lunedì (serie = 0,75·F5 + 0,25·VG). Sensibilità descrittiva 10% e 40%.
Si misura contro F5 da sola sulle stesse settimane: composto l'anno, Sharpe su 52 settimane, discesa più grande, ogni anno 2021-2024, guadagno medio nelle settimane con Bitcoin sopra +5% e sotto −5%;
esame in vigore (`asticella.esame`) sulla serie di VG da sola **e** sulla miscela; correlazione con F5, con G1, con la 184 A; beta verso Bitcoin; conto senza la settimana migliore.
**Condizione per dire la miscela promettente** (tutte, scritta prima):
1. Sharpe della miscela almeno 0,10 sopra F5 da sola;
2. discesa più grande non più profonda di F5;
3. guadagno medio nelle settimane con Bitcoin sopra +5% sale rispetto a F5 da sola;
4. composto l'anno della miscela almeno l'80% di quello di F5;
5. correlazione di VG con F5 sotto 0,3;
6. **a mercato fermo**: la serie VG − e·m, dove e è l'esposizione della settimana e m il rendimento medio settimanale del paniere (netto di funding, tutte le settimane dello sviluppo), ha media positiva e **t robusto almeno 2**;
   in aggiunta, descrittivo: VG contro la stessa parte con esposizione fissa uguale all'esposizione media (il vero guadagno della quantità variabile);
7. la miscela resta sopra F5 per Sharpe senza la settimana migliore di VG.

## Conto delle prove
Famiglia nuova («parte lunga con quantità dalla volatilità»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentonovesima.py`, `RISULTATI_DUECENTONOVESIMA.md`, `risultati_duecentonovesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`209: VG: Bitcoin ed Ether in acquisto con la quantità decisa dalla volatilità (Moreira-Muir 2017; idea del proprietario «la volatilità scende nei rialzi»): A finestra 30 giorni, B 7 giorni, soglia = mediana storica; miscela 75/25 con F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
