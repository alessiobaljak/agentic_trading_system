# Prova 280 (MV): il filtro di tendenza con cinque finestre fisse, senza sceglierne una

Regole di strategy-scout del 19 dicembre 2026 (giro delle 20:17; bozza `research/programma7/bozze/regole_filtro_cinque_finestre_2026-12-19.md`), **scritte prima di ogni calcolo**: nessun rendimento, media o grafico guardato. Numerate e committate dalla sessione principale; le esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Fatto visto**: la revisione della prova 278 (`audits/reports/2026-12-19-PROVA278.md`) dice che la finestra dei 20 giorni è **la più alta del suo intorno** (16-24 giorni: +460% / +1.057% / +2.004% / +1.816% contro i +2.441% dei 20) e la 275 regge fra 16 e 24 giorni. Un vantaggio che dipende da una finestra scelta guardando il 2022-2024 è fragile in avanti.
* **Ragionamento**: la scelta di una finestra è un parametro in più da imbroccare; un voto di più finestre fissate prima toglie il parametro, abbassa il rumore (il segno di una media vicina al prezzo cambia spesso) e costa meno in giri inutili. Studi: Moskowitz-Ooi-Pedersen, JFE 2012 (tendenza a più orizzonti, 1-12 mesi, combinati); Zarattini e altri 2025 (già la prova 184 sulla sola tendenza).
* **Registro** (`--cerca tendenza`, `Zarattini`, `finestra`): 184 usa più orizzonti ma **come segnale**, non come conferma del funding; 275 e 278 usano solo 20 giorni (e 7, 50, 1 giorno **separati**). Nessuna prova vota fra più finestre come filtro.
* **Stima**: se regge, il paper può usare un filtro meno fragile con il 70-90% del vantaggio di T1_s; probabilità 0,4; valore: ridurre il rischio che la finestra dei 20 giorni sia fortuna; **atteso circa 25 USDT l'anno su 1.000** (stima mia: +60 punti l'anno di valore protetto × 0,4).

## Strategia e motore
G1 e F5 **al 300%** con lo stop del conto vero, nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del calcolo»; per F5 `periodi_F5`, per G1 `periodi_G`), copiato nel file della prova. Senza il filtro deve ridare `risultati_duecentocinquantasettesima/base_G1.csv.gz` e `base_F5.csv.gz` (capitale finale entro lo 0,1%). Il filtro T1_s è quello della prova 275/278 (`duecentosettantacinquesima.py`, `duecentosettantottesima.py`), importato e non modificato; ogni tendenza si legge solo con le righe del pannello prima del giorno (o del lunedì) di decisione.

## 2. Il segnale (fissato)
Cinque finestre **fisse** della media: 10, 15, 20, 30, 50 giorni (T1 con quella finestra). Per ogni moneta e giorno, `q` = quota delle finestre calcolabili che dicono «su» (per il lato comprato) o «giù» (per il venduto). Nessun'altra finestra, nessuna scelta sui dati.
* **MV-m** (maggioranza): resta il candidato se almeno 3 su 5 d'accordo (modo «sempre», come T1_s).
* **MV-g** (graduata): il peso della moneta si moltiplica per `q` (0, 0,2 … 1) e poi i pesi di ogni lato si rifanno come in G1/F5 (inverso della volatilità, somma 1).
Se un lato resta con meno di 5 monete il filtro su quel lato non si applica (come la 275). Moneta senza finestre calcolabili: «d'accordo».
Varianti: {MV-m, MV-g} × {G1, F5} = **4**. Nessuna scelta sul 2021: le 4 si misurano tutte.

## 3. Cancello 0
Correlazione (quota di giorni-moneta con lo stesso stato) fra MV-m e T1_s: si riporta; se sopra 0,95 si scrive che è T1_s con un altro nome e la prova dice solo che il risultato non dipende dalla finestra.

## Esame (come la 275/278)
Cinque punti sul 2022-2024 contro la stessa strategia senza il filtro, stesso motore e stessi costi: (1) rendimento composto più alto e in almeno 2 anni su 3; (2) Sharpe non più basso; (3) somma dei giorni in perdita più piccola; (4) discesa oraria non più profonda di oltre 3 punti; (5) `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con **tutte le varianti nel conto** (famiglia «la tendenza del prezzo come filtro delle scelte del funding», quella della 275) e nessun anno negativo. Si scrive accanto, senza peso, il confronto con T1_s. Rapporto: rendimento l'anno, Sharpe, discesa, spese, stop, settimane migliori tolte. Costi: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding vero.
In più, **robustezza** (è il fine della prova): le singole finestre 10, 15, 20, 30, 50 con lo stesso motore, solo da mostrare; MV conta come più robusta se il suo vantaggio sul 2022-2024 è almeno il 70% di quello di T1_s e **non sta sotto la peggiore delle cinque finestre singole**.

## Periodo di sviluppo e periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`, `vault.pannello_sviluppo`). **Avviso**: il periodo chiuso è già stato aperto per T1_s di G1 (prova 275) e di F5 (prova 278) la finestra di 20 giorni è stata proposta guardando il 2022-2024; ogni prova di questa famiglia sul chiuso è quindi una **seconda apertura** della stessa idea: la decide il proprietario, non si fa in automatico. La scelta fra varianti, quando c'è, si fa sul 2021 e si prova sul 2022-2024.

## Consegna
`research/programma7/duecentottantesima.py`, `RISULTATI_DUECENTOTTANTESIMA.md`, `risultati_duecentottantesima/` e `research/trials/duecentottantesima.csv`. A schermo al massimo 20 righe. Il file di verifica di strategy-researcher chiude le ambiguità prima del calcolo.

## Conto delle prove
4 varianti nella famiglia della 275 (N non cresce per la famiglia, cresce per le varianti).

## Riga del registro proposta
`MV: il filtro di tendenza con cinque finestre fisse (10, 15, 20, 30, 50 giorni) al posto dei soli 20, su G1 e F5 (revisione 278: finestra più alta dell'intorno; Moskowitz-Ooi-Pedersen JFE 2012): maggioranza o peso graduato; 4 varianti; sviluppo fino al 31 dicembre 2024.`

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 15 proposte** di `verifica_duecentottantesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le risposte alle
domande aperte:
1. Il mazzo di `asticella.esame` è quello completo (`mazzo()` con `serie_nuove()`, la libreria in fondo ad `asticella.py`): contiene già le 12 serie
   della 275, le 24 della 278 e le altre prove di oggi; la frase citata è la nota di `corretto_rivisto`, non dell'esame.
2. Le 10 serie delle finestre singole vanno in `risultati_duecentottantesima/solo_mostra/` con nomi che non cominciano con `giorni_` (non entrano nel
   conto); va bene così, senza voce di esclusione.
3. Pareggio: la moneta si toglie (`q` > 0,5 per restare); una finestra con il segno 0 non conta (né su né giù). Approvate come proposte.
