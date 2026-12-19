# Verifica della prova 278 (la tendenza di ogni moneta su G11 e su F5) — 19 dicembre 2026

Modalità verifica: nessun risultato di variante calcolato, nessuna regola o registro toccato. Letti: `DUECENTOSETTANTOTTESIMA.md` (commit adf9fcf, committato),
`DUECENTOSETTANTACINQUESIMA.md` con «Chiuso prima del calcolo», `verifica_duecentosettantacinquesima.md`, `duecentosettantacinquesima.py`
(`contesto`, `tendenze`, `pesi_e`, `pesi_sm`, `main`), `duecentocinquantasettesima.py` (`contesto`, `periodi_G`, `periodi_F5`, `simula`, `metriche`),
`tredicesima.segnale_fresco`, `ventiquattresima.pesi_banda`, `quarantacinquesima.tendenza_domenica`, `centosettantaquattresima.conta/rapporti_orari`.
Controlli sui dati dello sviluppo (solo con script, solo conteggi di pesi e segni, nessun rendimento) con `contesto()` della 275.

## Cosa regge senza interpretazioni
* **Tendenze al lunedì per F5**: `quarantacinquesima.tendenza_domenica` usa `C[lunedì-1]` (la domenica), cioè lo stesso `C[i-1]` di `tendenze`
  chiamata con `idx = lunedì − t0`. Nessun dato del lunedì entra. Lunedì di F5 verificati (le righe di inizio sono lunedì; 260 righe del pannello
  settimanale, le prime 52 prima del 4 gennaio 2021, le ultime 208 sono la prova).
* **Il motore** (punti 1-15 della 257) e le basi: `base_G11` finale ×31,344 (1 stop, giorni fermi 19735-19736), `base_F5` finale ×29,213 (2 stop:
  18671 ora 3 e 19734 ora 14, giorni fermi 18672-18679 e 19735-19736); entrambe 1.456 giorni, fino al 29 dicembre 2024, ripartenza «giusto».
* **Dati**: nessun lato di F5 scende sotto 5 monete (comprati min 8, venduti min 5); per G11 1 giorno ha il lato venduto a 4 (la base ha già meno di 5:
  il filtro non si applica, coerente con la 275); lati sotto 8 monete: F5 5 settimane (venduti), G11 5 giorni (comprati) e 42 (venduti). Quindi la regola
  dei 5 tocca solo poche settimane per F5.
* Segni 0 o non calcolabili nei lati (monete-giorno, già «d'accordo»): F5 su 10.236 monete-settimana T1 86, T2 26, T3 205, T4 39; G11 su 73.831 T1 710,
  T2 225, T3 1.567, T4 308. Nessuna moneta con peso e `C[i-1]` mancante in F5.

## Ambiguità, con proposta di chiusura

**1. Il contesto non ha ciò che serve a F5 e a G11 per il modo «e».** `contesto()` della 275 salva `Ud`, `sig`, `idx` (giornalieri) ma non il segnale di G11
né `lun`, `sig_s`, `S7`, `ps["U"]` come ingressi di `pesi_e`.
*Proposta*: nel file della prova si aggiungono: `ct_G11 = np.where(isfinite(sig), tre.segnale_fresco(pan, idx, Ud), nan)` con `Ud`, `sig` giornalieri;
`ct_F5 = np.where(isfinite(sig_s), −funding_7(pan, lun), nan)` con `lun = ps["lunedi"] − t0` (260 righe), `U = ps["U"]`, `sig = sig_s`. Controlli
di partenza (si fermano se falliscono): `pesi_e(ct_G11, Ud, sig, None) == W11` e `pesi_e(ct_F5, ps["U"], sig_s, None) == W5` (uguaglianza esatta).

**2. Le righe di F5 prima del 4 gennaio 2021 (52 righe, 18 con pesi diversi da zero).** Lo stato della banda di F5 e le spese della prima settimana
(`c174.conta` calcola il giro rispetto alla riga prima) dipendono da quelle righe; nella 275 lo stato di G1 parte il 4 gennaio senza storia, qui no.
*Proposta*: il filtro (tendenze, stato «e», pesi «s» e «m») si applica a **tutte le 260 righe** di F5, dalla prima con pesi, e le tendenze si calcolano per
tutte le righe; nei tre modi le righe prima del 4 gennaio sono filtrate come le altre. Le misure e la scelta usano solo le 208 righe da `righe[0]`. Per G11 lo stato
parte dal 4 gennaio come nella base (nessuna storia prima).

**3. Tendenze nelle prime righe di F5 (indici negativi).** `tendenze` usa `C[idx-8]` e `C[idx-2]`: con `idx < 8` l'indice diventa negativo e legge in fondo
al pannello (la riga 0 di F5 ha `lun = 5`). Non cambia i pesi (in quelle righe i pesi sono zero), ma è un errore di lettura.
*Proposta*: nella copia di `tendenze` della 278 ogni lettura con indice < 0 vale NaN (cioè «d'accordo»); T3 con meno di 50 righe di storia è NaN per `min_periods`.
Le monete con peso nelle prime righe con pesi (lunedì ≥ circa 35) hanno quindi T3 non calcolabile fino a 50 giorni di storia: «d'accordo».

**4. Il modo «e» con lo stato settimanale di F5.** Le regole dicono «lo stato della banda settimanale di F5» ma `pesi_e` è scritto per lo stato giornaliero.
*Proposta*: `pesi_e` si usa **identico** con le righe settimanali come «giorni»: una riga = un lunedì, `resta` e `entra` come in `vq.RESTA`/`vq.ENTRA`, entrate filtrate con
`tend[riga]` (+1 sale, −1 scende, 0 d'accordo), stato che passa al lunedì dopo, regola dei 5 sullo stato dopo le entrate filtrate (punto 2 delle verifiche della 275), lati
indipendenti. Il segnale di G11 per il modo «e» è l'unico cambiamento per G11 (punto 1).

**5. Dove entrano i pesi filtrati dentro `periodi_F5`.** `periodi_F5(cx)` legge solo `cx["ctx5"]["W5"]`: la usano `c174.conta` (spese a mercato e a limite, funding, lordo),
`c174.rapporti_orari` (le candele delle monete con peso), `w` e `apertura`. Il `W5` top-level di `cx` e `cx["W"]` non si leggono.
*Proposta*: per ogni variante `cxv = {**cx, "ctx5": {**cx["ctx5"], "W5": Wv}}` con `Wv` di 260 righe (peso senza il 300%, come W5), poi `periodi_F5(cxv)` e `simula(.., None, True, "giusto")`.
Per G11 `cxv = {**cx, "W": {"X": Wv}}` e `periodi_G(cxv, "X")` come nella 275. Nessun altro punto del motore cambia (spese, scarto di prezzo, funding e
stop restano quelli ufficiali). Il funding e il lordo di `c174.conta` sono calcolati sui pesi filtrati (così le spese e il funding del filtro sono dentro il conto).

**6. I «giorni» di F5 per i punti 1-4.** Le regole dicono «la serie dei giorni di `periodi_F5`», ma `periodi_F5` ha periodi settimanali (H = 168); i giorni sono l'uscita `E` di `simula`
(208 × 7 = 1.456 valori, dal 4 gennaio 2021 al 29 dicembre 2024).
*Proposta*: giorni di F5 = `s["E"]` di `simula`, `metriche(s, giorni_serie_F5, None)` con `giorni_serie_F5 = day0[0] + arange(1456)` (come la 257, `rendimento` = `E/E_ieri − 1`, giorni fermi dopo lo stop = 0).
Rendimenti degli anni, Sharpe su 365 giorni, giorni in perdita (`rendimento < 0` stretto) e somma delle perdite sono su questa serie, in corsa continua 2021-2024, come per G11.
I giorni a metà settimana sono quelli stimati dal motore (valore del conto ora 23 meno il funding in proporzione); il 31 dicembre di ogni anno cade a metà settimana: **non** si ricampiona sulle settimane.

**7. Le settimane per l'esame di F5.** *Proposta*: come per G11, lunedì-lunedì dalla serie dei giorni (`Eall[7::7]/Eall[:-7:7]`, 208 settimane, `lun_s = g0 + 7·arange(208)`); per F5 coincidono con le
settimane del motore. Le settimane del 2022-2024 sono quelle con lunedì ≥ 3 gennaio 2022 (come la 275); la settimana del 27 dicembre 2021 (fino al 2 gennaio 2022) è del 2021 per le settimane e per metà del 2022 per i giorni: non si cambia niente.

**8. «Monete tolte» e scelta a parità per F5.** La 275 le conta per giorno; F5 decide ogni lunedì. *Proposta*: per F5 le «tolte» sono per **settimana** (per lato: monete con peso ≠ 0 in F5 senza filtro e peso = 0 nella variante; per «m» le dimezzate a parte), media sulle 208
settimane; per la scelta a parità del 2021 la media sulle settimane con lunedì nel 2021 (52 righe). I giorni-lato spenti dalla regola dei 5 per F5 = settimane-lato. Per G11 uguale alla 275 (giorni).

**9. «Le stesse 12» e «tutte le chiusure».** La frase elenca fra parentesi «regola dei 5» e «tendenza non calcolabile d'accordo» come se fossero varianti. *Proposta*: le varianti sono solo 4 tendenze × 3 modi per strategia (T1_e … T4_m): 24 in tutto; la regola dei 5 e il «d'accordo»
valgono per tutte come nella 275 (punti 1-14: stato di G1 puro in s e m, coefficiente 0,5 in m con inverso della volatilità e poi somma 1 per lato, segno 0 = d'accordo, ecc.). Per G11 «G1 puro» si legge «G11 puro» (stato = `W11`); per F5 «F5 puro» (= `W5`).

**10. Il modo «m» per F5 e G11, regola dei 5.** Va letto come nella 275: si contano le monete **d'accordo**; sotto 5 il lato torna come senza filtro quella settimana (giorno per G11). Con lati di 8-26 monete il caso è raro per F5 (5 settimane-lato sotto 8): nessuna deroga.

**11. Il controllo della base: «stop negli stessi giorni».** `base_G11` e `base_F5` non contengono gli stop; la 275 aveva `stop_rif` vuoto nel codice. *Proposta* (si ferma se uno solo non regge): finale entro lo 0,1% di `base_G11.csv.gz` / `base_F5.csv.gz` (colonna `capitale_fine_giorno`, 1.456 giorni, anche la differenza massima giornaliera
scritta); stop di F5 uguali a quelli di `risultati_duecentocinquantasettesima/controlli.json` (`F5_criterio_15.stop_174`: giorno 18671 ora 3, giorno 19734 ora 14); per G11 i giorni con `rendimento == 0` identici a quelli della base (19735 e 19736) e un solo stop; ripartenza «giusto».

**12. Le due scelte del 2021 e il file.** *Proposta*: un solo `scelta_2021.json` con due chiavi `G11` e `F5` (scelta, rendimento 2021 di ogni variante, parità, monete tolte), scritto **dopo** le 24 corse ma **prima** di calcolare i cinque punti e l'esame (come la 275); la scelta di una strategia non guarda l'altra; le righe del registro portano come nota «scelta sul 2021». T1_s e T1_m
di G11 e di F5 sono già fra le 24: «accanto, senza peso» significa solo che la tabella finale le mostra sempre (anche se non scelte) con le stesse colonne; nessuna corsa in più.

**13. L'esame con le «24 varianti nel conto».** Non dice se è una chiamata sola o due. *Proposta*: **una sola** chiamata `ast.esame(nuove, cand)` con `nuove` = le 24 serie settimanali nette (nomi `G11_T<n>_<modo>_278`, `F5_T<n>_<modo>_278`) e `cand` = le due scelte (una per strategia); l'esito di ogni strategia si legge dalla sua voce
`in_vigore`. «Nessun anno negativo» dagli anni solari della serie dei giorni della scelta (2021 dal 4 gennaio, 2024 al 29 dicembre). La serie `G1_T*_275` non entra in `nuove` (non fanno parte delle 24). Accanto, come numero non ufficiale, la chiamata con le sole 12 della strategia. Se i due modi di conto dessero esiti diversi, il verdetto resta quello della chiamata con le 24 (è quello scritto). *Domanda per la sessione principale*: va bene non
includere le 12 serie della 275 nel conto, anche se la famiglia è la stessa? (`asticella.gruppi` conta famiglie per correlazione: le serie G11 e G1 potrebbero cadere nella stessa famiglia.)

**14. I confronti dei cinque punti e il «senza filtro».** *Proposta*: ogni strategia si confronta con la **propria** base (`base_G11`, `base_F5` ricalcolate dal motore e verificate al punto 11) sul 2022-2024: composto dalla stessa corsa continua (da `E[i21]`, fine del 31 dicembre 2021 per G11; per F5 il 31 dicembre 2021 cade a metà settimana), anni 2022/2023/2024, Sharpe dei giorni 2022-2024, somma dei `rendimento` negativi, discesa oraria 2021-2024 (`−0,03` di margine, come la 275: `disc_variante ≥ disc_base − 0,03`), differenza settimana per settimana con t sulle settimane efficaci. Esito «promettente» solo con i 5 punti veri; i due esiti separati.

**15. Il registro e il conto.** *Proposta*: `research/trials/duecentosettantottesima.csv` con id variante `G11_T1_e` … `F5_T4_m` (24 righe), più `G11_senza_filtro`, `F5_senza_filtro` (riferimento) e le due righe di controllo `controllo_base_G11_contro_257`, `controllo_base_F5_contro_257`; seme 0; scala di tempo
«giornaliera con candele a 1 ora» per G11 e «settimanale con candele a 1 ora» per F5; ogni variante in errore registrata come `ERRORE`. Il conto per l'esame è 24: le quattro righe di riferimento e controllo non contano. File dei giorni: `giorni_<G11|F5>_<tendenza>_<modo>.csv.gz` come scritto.

**16. Il tempo di calcolo e come lanciarlo.** La 275 (G1, 12 varianti, base e controllo) ha impiegato 313 secondi. La 278 sono due strategie: G11 come la 275 (stessa velocità, circa 5 minuti), F5 con 208 periodi da 168 ore e le candele delle monete usate (letture
una tantum con cache). *Stima*: 15-25 minuti in totale, oltre il limite di 10 minuti di una chiamata in primo piano. *Proposta*: lanciarla in background (`nohup`, log su file in `risultati_duecentosettantottesima/`), un registro delle varianti scritto a ogni variante finita (non alla fine), così
un'interruzione non perde le righe già fatte; nessun rilancio automatico: un riavvio riparte da zero e le righe già registrate restano (solo aggiunta).

## Nota di efficienza (non una ambiguità)
Per s e m i pesi (4 tendenze × 2 modi × 2 strategie = 16 casi) si ricavano da `W11`/`W5` già calcolati; per «e» servono 8 corse di stato (4 per strategia; quella di F5 su 260 righe è istantanea). Il motore orario si lancia 24 volte più 2 basi.
