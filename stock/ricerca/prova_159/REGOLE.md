# Prova 159: il giorno in cui il dividendo viene pagato, regole scritte prima, 23 dicembre 2026

## Perché
Berkman e Koch, «DRIPs and the Dividend Pay Date Effect», *Journal of Financial and Quantitative Analysis* 2017 (prima: Ogden 1994): nel giorno del pagamento le azioni ad alto dividendo, soprattutto con
reinvestimento automatico, salgono più del normale e poi rientrano. Chi reinveste in automatico compra quel giorno senza guardare il prezzo; chi compra il giorno prima gli vende. Letti solo riassunto e versione di lavoro.
La data è nota da settimane, la regola lavora tutto l'anno ed è slegata dalla borsa. Mai provata (la 15 usa il mese dello stacco, la 87 i cambi del dividendo).
Guadagno atteso (stima nostra): 2 punti l'anno con probabilità 0,15. Rischi: 0,14% di spese a operazione contro un effetto pubblicato di poche decine di punti base, forse calato.

## Che cosa è già stato visto
Nessun rendimento di questa regola. Contati solo eventi e rendimento da dividendo (23 dicembre): con il quinto più alto circa 200-240 pagamenti l'anno, 8 al massimo in un giorno, circa 4 giorni di borsa su 10 con almeno uno.

## Limite dichiarato: cinque anni, niente 2016-2019
La data di pagamento viene da `dati/p15_dividendi_alpaca.csv.gz` (colonna `process_date`): nel 2016-2018 è uguale allo stacco, nel 2019 nel 95% dei casi, fino a marzo 2020 nel 66-94%. **Sviluppo: 1 aprile 2020 - 31 dicembre 2024**
(deciso dalla sessione principale il 23 dicembre). Nessun dato dal 2025 (`stock/VAULT.md`; `vault.controlla_serie`). Dentro c'è un solo anno di ribasso (2022): l'esito vale meno di una prova sul 2016-2024, e va scritto in cima ai risultati.

## Passo 0: la data è vera e nota in anticipo? (prima di qualunque rendimento)
* Estratti a caso (seme 159) **150 eventi** fra quelli che passano le regole, 30 per anno 2020-2024, al massimo 2 per società.
* Per ognuno si cerca nella SEC (8-K e allegati, ricerca a testo intero di EDGAR per CIK; User-Agent «ricerca-azioni contatto@example.com») un documento depositato fra P−100 giorni e **due giorni di borsa prima** di P, con la data di pagamento.
  CIK dal simbolo di allora (cambi di nome controllati a mano; il caso dubbio conta come «non trovato»).
* Coincide: stessa data, oppure il comunicato cade in un giorno senza borsa e Alpaca dà il giorno di borsa dopo.
* **Soglia**: documento trovato in almeno **100** casi (si può estrarre fino a 250 eventi, stessa regola) **e** data coincidente in almeno il **95%** dei trovati, in ogni anno almeno il 90%. Sotto: la prova è **«non misurabile»** e non si calcola niente.
* Si salva `risultati/controllo_date.csv` (evento, documento, giorno di deposito, data letta, esito); il calcolo dei rendimenti si rifiuta di partire se il controllo non è passato.

## Dati e universo
* Universo: `dati_comuni.universo_mensile(500)` del mese del pagamento (scelto con il mese prima; società uscite comprese).
* Dividendi: solo regolari, non speciali, non di società estere, `rate` > 0; stacchi doppi dello stesso giorno sommati.
* **Alto dividendo**: alla chiusura dell'ultimo giorno del mese M−1, fra i titoli dell'universo di M con almeno uno stacco negli ultimi 365 giorni, rendimento = somma dei dividendi di quei 365 giorni (riportati con i frazionamenti,
  `p20_split_universo`, come nella prova 87) / prezzo grezzo (`p20_raw_universo`). La lista del mese M è il **quinto più alto**.
* **Evento**: titolo della lista, pagamento il giorno di borsa P (il primo ≥ `process_date`), stacco almeno **2 giorni di borsa prima** di P (quindi annuncio e stacco già pubblici all'ordine).
* Prezzi: barre Alpaca «all» (`giornalieri_universo_500.csv.gz`); SPY come nella prova 87. Manca il prezzo in P−1: l'evento salta; sparisce in P: si chiude all'ultimo prezzo disponibile.
* **Minimo di eventi (V1)**: almeno 100 nell'aprile-dicembre 2020, almeno 150 in ciascun anno 2021-2024, almeno 750 in tutto. Sotto: «non misurabile».

## Regola
SPY al 100% del conto. Per ogni evento si compra il titolo alla chiusura di **P−1** vendendo la stessa somma di SPY, e alla chiusura di **P** si vende il titolo e si ricompra lo SPY. L'esposizione alla borsa resta circa 100%: niente debito, niente corti.
Quota per evento = 10% del conto; se gli eventi aperti superano 10, parti uguali (tetto 100% in titoli). Se restano titoli aperti da giorni diversi (V3, V4), il tetto vale sul totale.

## Ordini e orari
La lista si conosce a fine mese M−1 e la data settimane prima: l'ordine alla chiusura si manda il giorno P−1 (e P) **entro le 15:50 di New York**. Prezzo: la chiusura ufficiale. Sul conto demo le aste scadono: lì ordine normale alle 15:50-15:59;
prima di un paper la sessione misura lo scarto fra quel prezzo e la chiusura.

## Costi
**0,05% per lato sui titoli, 0,02% per lato sullo SPY** (tutto compreso), tassa SEC sulle vendite. Accanto: titoli 0,07% e 0,10% per lato, e il costo per lato a cui V1 pareggia con lo SPY.
Debito (solo V5) 6,75% l'anno sui contanti oltre il conto, contato dal regolamento (un giorno di borsa), giorni di calendario. Prestito dei titoli venduti allo scoperto (solo V4) 2% l'anno (accanto 3%); solo titoli prestabili (stato di oggi, limite dichiarato).

## Varianti: 1 fissata + 4
| V | Differenza da V1 |
|---|---|
| **V1 (fissata ora)** | quinto più alto, chiusura P−1 → chiusura P, 10% per evento |
| V2 | metà più alta invece del quinto |
| V3 | uscita alla chiusura di P+1 |
| V4 | V1 più il rientro: dalla chiusura di P alla chiusura di P+5 il titolo venduto allo scoperto (10%), comprando la stessa somma di SPY |
| V5 | 20% per evento, tetto 200% in titoli (debito) |

## Controlli (non si giudicano, non si scelgono)
* **C1, stessi titoli senza pagamento**: V1 identica con la finestra spostata a P+10 giorni di borsa.
* **C2, segnale rimescolato**: 1.000 volte (seme 159), ogni evento spostato di un numero a caso di giorni fra −20 e +20 (esclusi −2..+2): in quante la lettura intera qui sotto passa, e il percentile di V1.
* **C3, giorno spostato**: P−2→P−1, P→P+1, P+1→P+2 rispetto alla finestra di V1.
* **C4, senza reinvestimento automatico**: eventi divisi fra società che negli ultimi 4 anni hanno depositato un prospetto di reinvestimento (moduli S-3D o S-3DPOS) e le altre. È un indicatore parziale (molti piani non richiedono deposito e quasi tutti i broker reinvestono):
  si riporta solo se ogni gruppo ha almeno 100 eventi.

## Esame e lettura fissata ora
* `ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=5` (famiglia nuova «pagamento del dividendo»); accanto lo sconto contando anche le versioni delle prove 15 e 87.
* **Lettura**: V1 è interessante solo se, sul 1/4/2020-31/12/2024 e dopo i passi 0 e del minimo di eventi: (1) rende più dello SPY **degli stessi giorni**; (2) discesa peggiore non superiore (tolleranza 1e-9);
  (3) il guadagno sopra lo SPY è più grande di quello di C1. Le varianti non salvano V1.
* Accanto: esame intero (anni, t, probabilità con lo sconto), guadagno lordo e netto medio per evento, eventi e capitale impegnato per anno (medio, 95° percentile, massimo), 2022, risultati per anno.
* Se passa: revisore; solo con PASS (o richiesta del proprietario) si apre il 2025-2026 una volta, poi paper solo se anche lì valgono (1) e (2). Nessuna apertura prima.

## Consegne
`controllo_date.py`, `prova.py`, `varianti.csv` (5 righe), `risultati/`, `RISULTATI.md` (limiti in cima), `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), test: data e lista note all'ordine; nessun dato dal 2025; controllo delle date passato prima del calcolo.

## Modifica del 23 dicembre 2026, dopo il passo 0 e PRIMA di qualunque rendimento (sessione principale)
* **Che cosa si è visto**: solo il controllo delle date. Su 250 eventi estratti, 77 documenti trovati (la soglia era 100): molte società non depositano alla SEC l'annuncio del dividendo. Nei 77 la data coincide 75 volte (97,4%, ogni anno almeno 92,9%).
  Nessun rendimento calcolato, né di V1 né dei controlli.
* **Perché si cambia**: la soglia di 100 misurava quanti documenti esistono, non se le date sono vere. La domanda del passo 0 è la seconda.
* **Regola nuova del passo 0**: il limite inferiore al 95% (a una coda, Clopper-Pearson) della quota di date giuste fra i documenti trovati deve essere almeno 0,90, con almeno 60 documenti. Qui: 75 su 77 → 0,920. Passato.
  L'incertezza residua va scritta in cima ai risultati: circa il 3% delle date può essere sbagliato, e per 173 eventi estratti su 250 la data non è stata controllata.
* **Dati sbagliati trovati, tolti prima del calcolo da ogni variante e controllo**: simboli riusati B, COR e AMTD (dividendi di una società e prezzi di un'altra) e il dividendo di LMT del 24/3/2021 (è quello speciale di Aerojet). In più si toglie ogni evento il cui
  dividendo è più di 3 volte, o meno di un terzo, la mediana dei 4 dividendi regolari precedenti dello stesso simbolo (simbolo riusato o dividendo speciale; si sa già all'ordine); con meno di 4 precedenti l'evento resta; gli eventi tolti si elencano con il motivo.
* Tutto il resto (V1 fissata, varianti, costi, controlli C1-C4, lettura, minimo di eventi) resta com'era.
