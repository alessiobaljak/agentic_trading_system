# Prova 199 (EU) — monitoraggio e rimozione a pronti con l'uscita di N3 e 7 giorni

Regole di strategy-scout del 12 dicembre 2026 (sera), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (sera), **scritte prima di ogni calcolo**; il numero lo assegna la sessione principale. La esegue strategy-researcher
(prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Le prove 21 e 43 hanno visto la direzione giusta ma hanno bocciato per le code**: E1 (etichetta di monitoraggio) 88 eventi, 68% vinti, ma −1,06% di media perché
  DEGO ha fatto +295% contro lo short; E2 (rimozione a pronti) 62 eventi, 69% vinti, ma −21,2% per ALPACA +1.796% in una settimana. Nessuna delle due aveva l'uscita
  a +30% che ha reso valida N3 (p 0,0001): la 21 è anteriore a N3 (`programma6/VENTUNESIMA.md` contro `TRENTESIMA.md`). La 43 (Q2) ha provato lo short a 24 ore dopo 5 minuti:
  +3,08% su 150 (p 0,024), con l'8,75% già perso in quei 5 minuti. **Mai provato**: entrata più tarda (giorno dopo, quando il crollo di notizia è finito) con tenuta
  di 7 giorni e uscita a +30%, che taglia la coda che ha ucciso la 21.
* **Chi perde dall'altra parte**: dopo l'annuncio chi tiene la moneta a pronti la vende a rate (liquidità che scompare, la borsa smette di fare mercato); i perpetui
  restano affollati di long retail. N3 vive della stessa dinamica (monete senza compratori).
* **Non è già provata** (`--cerca monitor`, `Q2`, `rimozione`): 21 (senza uscita, orizzonte e entrata diversi), 43 (24 ore, 5 minuti dopo). Nessuna ha uscita a +30% con 7 giorni.
* **Stima onesta**: casi E1+E2 in tutto 150 fino al 2026; fino al 31 dicembre 2024 il numero va contato al cancello 0 (aspettativa: 90-110). Se riesce +4% a evento,
  circa 25 eventi l'anno, 5% del conto a operazione: **+5 punti l'anno (+50 USDT)**; per operazione +4-6%. **Probabilità 0,10** (direzione già vista in 21 e 43, ma Q2
  fa solo +3%, il 2026 era più debole e dopo i costi una tenuta più lunga paga più funding). **Atteso circa 5 USDT**.

## Periodo di sviluppo e periodo chiuso
* **Sviluppo: annunci dal 2022 (primo annuncio disponibile) al 31 dicembre 2024**, uscita compresa solo se l'operazione finisce entro il 31 dicembre 2024
  (altrimenti l'evento si scarta e si dice quanti). Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`); per passare lì: media a evento positiva dopo i costi,
  almeno metà di quella dello sviluppo, peggiore operazione non oltre la peggiore dello sviluppo.
* Nota di onestà: gli eventi sono gli stessi della 21 e 43 (prezzi già visti con un'altra regola); la regola nuova (entrata, tenuta, uscita) è fissata qui senza
  guardare. Lo si dice nell'esame: la prova non è «vergine» come un dato nuovo.

## Dati (già disponibili)
`programma6.annunci.eventi_monitoraggio()` e `eventi_rimozione()` (ms, annuncio, sigla); `annunci.perpetuo(sigla, simboli)`; ammissione come
`quarantatreesima.ammessi(pan, eventi)`; operazione come `quarantatreesima.operazione` (short moneta, long Bitcoin); candele a 1 ora con `vault.ore_sviluppo`.
Cancello 0: quanti eventi per gruppo (E1, E2) e per anno fino al 31 dicembre 2024, quanti con il perpetuo da almeno 30 giorni, quante monete diverse.

## La regola (fissata)
* Eventi: E1 e E2 insieme (un solo gruppo «annunci di allontanamento»); se una moneta ha E1 ed E2 a meno di 14 giorni, conta il primo. Perpetuo di Binance esistente da
  almeno 30 giorni; non Bitcoin né Ether.
* **Entrata**: A all'apertura del giorno UTC dopo l'annuncio; B alla prima ora piena che comincia almeno 2 ore dopo l'annuncio.
* **Uscita**: +30% contro (massimo orario, come N3) oppure 7 giorni dopo l'entrata. Short la moneta, long il Bitcoin per lo stesso valore; costi 0,05% a mercato,
  scarto 0,02% (0,01% sul Bitcoin), funding vero.
* Le 2 varianti sono A e B; nessuna altra (né tenute diverse, né solo E1 o solo E2: si riporta E1 e E2 a parte per capire, senza decidere).

## Esame (con pochi casi)
Come le prove a eventi (`trentesima.esame`): media > 0 con p ≤ 0,01 diviso il numero di prove a eventi (lo scrive la sessione principale), bootstrap sulle settimane, due metà
positive, senza i 5 migliori positiva; in più: intervallo al 95% della media; controllo con le stesse monete in 20 giorni a caso (differenza p ≤ 0,05, come la 105);
per anno 2022, 2023, 2024; la quota delle uscite a +30% (se sopra 50% e il guadagno viene solo da lì, si dice come in 74); il crollo già fatto prima dell'entrata
(descrittivo). **Promettente solo se** valida e con almeno 60 eventi usabili; con meno la prova è «inconcludente» e si rimanda al paper (forward).

## Conto delle prove
Famiglia «annunci di Binance a eventi» (con 21, 43), 2 varianti: +2; la sessione principale conferma.

## Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<NOME>.md`, `risultati_<nome>/` (eventi_A.csv, eventi_B.csv), varianti in `research/trials/`. A schermo al massimo 20 righe.
Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`199: EU: monitoraggio e rimozione a pronti di Binance con le regole di N3: short la moneta (long il Bitcoin) dal giorno dopo l'annuncio (A) o 2 ore dopo (B), uscita a +30% o 7 giorni; sviluppo fino al 31 dicembre 2024.`
