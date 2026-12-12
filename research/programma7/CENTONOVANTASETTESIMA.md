# Prova 197 (PF) — F5 con il funding che dura: quanto spesso la moneta è fra le più affollate

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Bozza di strategy-scout, 12 dicembre 2026 (pomeriggio), **scritta prima di ogni calcolo**; il numero 194-197 è provvisorio (lo assegna la sessione principale, che committa e mette la riga nel registro).
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Fonte**: idea mia (strutturale su F5, il motore che rende di più), con il ragionamento di Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087, 2023 (il carry crypto è ampio e cade nei crolli: le posizioni affollate a lungo sono le più pericolose per chi le tiene) e la
  parte «persistenza» di Koijen, Moskowitz, Pedersen e Vrugt, «Carry», JFE 2018. Numeri da riverificare sui testi.
* **Ragionamento (chi perde dall'altra parte)**: F5 vende le monete dove i long pagano di più nell'ultima settimana. Una moneta con funding alto una sola settimana (una fiammata) è un rumore; una moneta dove i long pagano **da un mese** ha una folla fissa che non può uscire, e lì
  il funding continua e il crollo arriva più duro. F5 oggi guarda 7 giorni (`funding_7`) e non distingue il rumore dalla folla fissa. Qui il segnale è la **durata** del primato di funding, su 30 giorni.
* **Non è già provata**: `--cerca` su `persist`, `frazione`, `durata`: 0. Vicine: F3/F5 (livello del funding a 7 giorni), F8 (funding rispetto alla storia della stessa moneta, z su 26 settimane: relativo a sé, non alle altre), 186 e 193 (funding diviso rischio, cambio del funding): nessuna misura la
  frequenza con cui la moneta sta nel quinto più caro. **Rischio detto, alto**: correlazione con F5 probabilmente sopra 0,6 (è F5 con più memoria): il cancello 0 può fermare la prova; la scrivo comunque perché è la variante strutturale di F5 che nessuno ha ancora misurato.
* **Stima onesta (1.000 USDT l'anno)**: se riesce, +10 punti su F5 (+100 USDT, sostituisce); probabilità 0,05. **Atteso circa 5 USDT**.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 30 giorni di funding (si dice la data vera) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la
  sessione principale se la prova passa esame e revisione; per passare lì: netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura. Il 2021 conta solo dal primo lunedì ammesso (si dice).

## Dati (già disponibili; nessuno nuovo)
* Funding giornaliero per moneta: `pan["funding"]` (somma dei regolamenti del giorno, dal pannello `vault.pannello_sviluppo()`), come in `se.funding_7(pan, lun)`; universo `ps["U"]`. Nessun dato nuovo. Pesi e motore come la 189 e la 193.

## Il segnale (fissato), ogni lunedì 00:00 UTC con i soli dati fino alla domenica prima
Finestra: gli ultimi 30 giorni chiusi; la moneta entra con almeno 25 giorni validi di funding. Per ogni giorno si calcola il quinto alto e il quinto basso del funding giornaliero fra le monete dell'universo di quel giorno.
* **A — durata**: score = (giorni della finestra in cui la moneta è nel quinto più **alto**) − (giorni in cui è nel quinto più **basso**), diviso i giorni validi. **Short il 20% con score più alto**, long il 20% con score più basso (stesso verso di F5: dove i long pagano a lungo si vende).
* **B — mediana**: mediana del funding giornaliero sui 30 giorni (robusta ai picchi). Stesso verso (short la mediana più alta).
Entrata nel 20%, uscita sotto il 40% come F5. Il segno è quello di F5; il segno opposto non si prova.
Pesi e costruzione: **come F5** (inverso della volatilità a 30 giorni `ot.sigma_30`, banda 20/40 con `vq.pesi_banda`, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, motore della 174,
funding vero, costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Nessuna regola di ripartenza (come la 189; se la 174 ne ha una, si usa la stessa e si scrive).

## Le varianti (fisse, al massimo 2)
A e B come sopra. Nessun'altra finestra (14, 60 giorni), nessuna mescola con `funding_7`, nessun segno opposto.

## Cancello 0 (prima di ogni giudizio, descrittivo, senza guardare i rendimenti)
Correlazione per rango media fra A (e B) e il segnale di F5 (`funding_7`) e quota di monete in comune con le liste di F5 e G1. **Se la quota in comune con F5 è sopra 60%, o la correlazione per rango sopra 0,6 in valore assoluto, la prova è F5 con un altro nome:
si ferma e si scrive** (lo si dice nella consegna come «F5 con memoria: nessuna differenza misurabile», senza calcolare rendimenti).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette delle varianti. In più: correlazione con F5 e con G1 sugli stessi
lunedì, Sharpe dopo F5 (come la 180), beta verso il Bitcoin del netto, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 (o l'Sharpe regge dopo F5)
e regge senza la settimana migliore.

## Conto delle prove
Famiglia di F5 (funding): conto +2, N invariato (conferma con `asticella.gruppi`).

## Cosa si consegna
`research/programma7/centonovantasettesima.py`, `RISULTATI_CENTONOVANTASETTESIMA.md`, `risultati_centonovantasettesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.
Se `research/data` non c'è (ricostruzione, `docs/SESSION_STATE.md`), si ferma al cancello 0 e lo si scrive.

## Riga del registro proposta
`197: PF: F5 con il funding che dura (strutturale; Schmeling-Schrimpf-Todorov, BIS 2023): A frequenza con cui la moneta sta nel quinto più caro in 30 giorni, B mediana del funding a 30 giorni; quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
