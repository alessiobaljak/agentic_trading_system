# Prova 85: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 16:32 di Greenwich, prima di qualunque calcolo di guadagno. Regole salvate nel commit 70d31c4b (file non modificato).

## Dove sta ogni spesa del forex (`forex/README.md`)
| Voce | Dove |
|---|---|
| Differenza fra i prezzi, commissione 0,007% inclusa | `spese.differenza(coppia, istante, forti)`, pagata intera quando si compra la coppia (`motore.prezzo`) |
| Scarto di ogni ordine | `spese.scarto(coppia)`, su ogni ordine, per 3 nelle finestre forti (`motore.prezzo`) |
| Spesa per 3 | finestre di ogni giorno del README (8:30, 10:00, 14:00 di New York; 7:00 o 9:30 e 12:00 di Londra; 13:45 o 14:15 di Francoforte) e riunioni di `banche_centrali.csv`: `motore.forti`. Alle 10:30 non cade; può cadere su un ordine rimandato |
| Differenza che si allarga fra le 16:55 e le 17:00 | già dentro `spese.differenza` |
| Interessi della notte, triple, margine | `spese.notte(coppia, giorni, lato)` su ogni posizione aperta alle 17:00 di New York (`motore.conto`) |
| Notti del 25 dicembre e 1° gennaio | non contate, come nella scelta fissa del README |
| Lira turca | non si usa |
| Leva | tetto 5 volte sugli obiettivi; il massimo raggiunto si scrive |
| Guadagno in dollari | posizione tenuta in unità di valuta e debito in dollari, valutata al cambio del momento |
| Prezzo mancante | sezione 3 delle regole (5 minuti per aumentare, primo prezzo per ridurre) |
| Posizioni valutate ogni sera | 17:00 di New York, ultimo prezzo prima |

## Letture scelte (la più ovvia e prudente)
1. **Calendario dei giorni** 2013-2015 costruito come `dati.calendario()` (lunedì-venerdì senza 25 dicembre e 1° gennaio).
2. **Cambi e serie fino a t−1**: per la decisione del giorno d si usano solo osservazioni con data precedente a d.
3. **Oscillazione pesata**: varianza pesata attorno alla media pesata sugli ultimi 250 rendimenti, dimezzamento 40; legami di Pearson a pesi uguali sugli stessi 250.
4. **Forma ferma**: `b` si calcola il giorno dell'aggiornamento (anche quando contiene 1/σ) e resta; `Σ` nel divisore si aggiorna ogni giorno. Per i segnali a finestra la forma si fissa all'entrata (e a ogni aggiornamento di intensità).
5. **"Da X a Y"**: si entra alle 10:30 di X e si esce alle 10:30 di Y, quindi il segnale è attivo nei giorni di decisione da X a quello prima di Y (A1 G−2 e G−1; A2 solo G−1; D2 i 4 giorni dal quinto ultimo; D3 da G−2 a G+2; D4 fino al giorno prima del primo dal 12). "Per 5 giorni" e "10 giorni" contano i giorni di decisione (G...G+4; i primi 10 del mese).
6. **A1**: chiusura di `ZQ=F` di G−3 (se manca, l'ultima precedente); `DFF` con data prima di G−3. Riunioni 2013-2015 dall'evento del calendario.
7. **A2**: mese pubblicato = mese prima di G. Se manca uno dei due (stima o previsione) la media è sull'altro.
8. **A4**: scarto tipico = deviazione standard di tutte le sorprese passate dello stesso evento (almeno 12), esclusa quella del giorno. Un dato di un giorno non di scambio passa al giorno di scambio dopo. `D` = media di tutte le z assegnate a quel giorno.
9. **A5, A6, C3**: serie di Yahoo allineate per data; rendimenti logaritmici; se l'ultima osservazione è più vecchia di 7 giorni di calendario il segnale è spento. Nella borsa americana (C3) i 22 rendimenti al quadrato sono in percento.
10. **A6**: i giorni sono quelli di `SPY`; la valuta è il cambio della banca centrale europea di quella data (o l'ultimo precedente); rendimento della valuta e dei fondi logaritmici; chiusura con le cedole.
11. **B1, C1, C4**: l'euro usa la Germania; per `i` nel segnale C4 si usa il tasso a tre mesi di C1. Se manca il dato degli Stati Uniti (aprile 2020 nel tasso a tre mesi) la classifica e C2 tengono il valore dell'aggiornamento prima, per al massimo 45 giorni.
12. **B3**: al terzo giorno di scambio del mese M vale il mese M−3; la media è dei 60 mesi prima di quel mese (almeno 60 presenti).
13. **B4**: media e scarto delle 104 somme di 4 settimane precedenti quella corrente.
14. **C3**: posto fra le ultime 500 = (posto − 1)/499, compreso il valore corrente; media di 5 giorni di `P`.
15. **C5**: rendimento di ogni valuta meno la media delle 15; oscillazione = radice della media pesata dei quadrati (dimezzamento 20) fino al giorno prima.
16. **C7**: ogni paese usa il suo mese (terzo prima; sesto per Australia e Nuova Zelanda; Stati Uniti terzo); valore = [log s(t−1) − media di log s fra 1.170 e 1.430 cambi prima] + variazione in 60 mesi del logaritmo dei prezzi del paese meno quella americana. Chi non ha 1.430 cambi esce.
17. **Tetto di 1,5 per valuta**: sulle 14 posizioni (il dollaro è la contropartita, non una posizione); poi il tetto di oscillazione e quello di 5 volte, in proporzione. L'esposizione massima in dollari si scrive.
18. **Soglia di 0,10**: si confronta con la quota tenuta, ai prezzi delle 10:30 e al valore del conto di quel momento. "Obiettivo zero" = esattamente zero.
19. **Ordine che inverte la posizione** senza prezzo entro le 10:35: si chiude al primo prezzo dopo e la parte nuova non si apre. Se il primo prezzo arriva dopo le 17:00 (e prima delle 10:30 del giorno dopo) la notte si conta prima.
20. **Versione B**: la serie di ogni segnale è la posizione `p_k` senza tetti né soglia; il rendimento va dal primo prezzo dalle 10:30 di d a quello del giorno di scambio dopo; la spesa fissa è 0,03% (V9) o 0,07% (E5) per un giro, quindi la metà per ogni unità comprata o venduta; niente interessi (la sezione 6 non li mette). Al primo giorno di un mese entrano solo i rendimenti chiusi entro la fine del mese prima.
21. **Versione C**: la costante fra 1 e 2 si cerca sulla media 2013-2015 dell'oscillazione attesa dopo i tetti; se non si raggiunge vale il bordo. Lo stato aperto/chiuso di ogni valuta parte chiuso nel 2013.
22. **Segnali da soli** e conti senza un pezzo: stesso programma intero (tetti, soglia, spese, interessi) con le altre quote a zero.
23. **Versi a caso**: ogni conto gira il verso di ciascuno dei 21 segnali per tutti i nove anni (moneta, seme 85); "fa meglio" = guadagno netto finale più alto di A.
24. **Solo V9**: si azzerano le cinque emergenti nella somma, prima dei tetti.
25. **Prima delle spese**: movimento dei prezzi delle posizioni, senza differenza, scarto e interessi; gli interessi si dividono in pagati e incassati (dentro c'è la differenza dei tassi e il margine).
26. **15 gennaio 2015**: posizioni di A decise il 14 gennaio alle 10:30, dalle 17:00 del 14 alle 17:00 del 15.
27. **Operazione** (per il file): una posizione su una valuta dall'apertura alla chiusura o all'inversione; si conta anche il numero degli ordini.
28. **Dati**: il file del calendario era in `tmp/` con alcune righe del 1° gennaio 2025 (giorno = Teheran più un'ora): tagliate e l'originale cancellato. La pagina della banca norvegese, salvata un momento per guardarne la struttura, conteneva mesi dal 2025: cancellata subito, valori dopo il 2024 non usati. Gli altri dati si riscaricano con `scarica.py`, tagliati in memoria.

## I quattro controlli della sezione 10, prima di ogni rendimento (2 gennaio 2027, 16:33 di Greenwich, `controlli.py`)
Prima, i conteggi della sezione 5 (`conteggi.py`, 16:31): A1 26 riunioni su 71 (20 su, 6 giù; 37 col contratto, 34 con la previsione), A2 68 su 108 (27 su, 41 giù), A3 25 su 75 con la previsione, per anno identici alle regole; A4 562 giorni con un dato (regole: 569) e 71 su 100 con un dato negli ultimi cinque; D1 50 mesi; D2, D3, D4 36, 36, 9. Nessuno scarto per A1, A2, A3.

1. **Niente futuro**: 20 date a caso (seme 85), tutti i 21 segnali rifatti con i dati tagliati alla data, confrontati su tutti i giorni dal 2013 fino alla data: differenza massima 0. Passa.
2. **Verso a mano**: A1 12-13 dicembre 2016 le nove valute vendute (dollaro comprato); A3 sorpresa del 14 luglio 2016 sterlina comprata; B4 settimana del 27 febbraio 2016 (z 1,64) yen venduto (USDJPY comprato); D1 settembre 2022 (Q da 1.500 a 3.500) corona venduta (USDNOK comprato); C7 luglio 2024 yen sceso (0,39 in logaritmo) yen comprato. Passa.
3. **Posizioni**: oscillazione attesa di ogni segnale uguale a |I|·u·m (scarto massimo 6e-17; ogni pezzo di A6 al massimo u/radice di 3); 14 posizioni più il dollaro fanno zero; tetti rispettati ogni giorno (valuta al massimo 1,5; oscillazione 20%; somma 5). La gamba in dollari arriva a 3,57 volte il conto (lettura 17). Passa.
4. **Ordini a mano**, 12 e 13 giugno 2019 (mercoledì): su EURUSD e USDJPY entrata, uscita, unità, notte tripla e interessi in dollari a mano uguali al programma; movimento del conto uguale alla somma dei flussi (-59,8194 dollari). Passa.

## Difetto nelle date di Yahoo, corretto (segnalato dalla sessione principale; scritto il 2 gennaio 2027 alle 16:56 di Greenwich)
* **Che cosa era**: `scarica.py` ricavava la data con la differenza d'orario di oggi. Per `ZQ=F`, `HG=F`, `TIO=F` d'estate la chiusura del giorno d risultava del giorno prima (731, 736 e 441 righe datate di domenica): sguardo avanti in A1 e A5. Ora la data si prende nel fuso della borsa. `^VIX`, `^GSPC`, EWW, EZA, EPOL, SPY: date identiche prima e dopo. I file `y_*` in `tmp/` hanno l'istante intero e non si usano.
* **Rendimenti già guardati**: sì. I conti delle 16:35-16:45 erano con le date sbagliate; tutto rifatto alle 16:49-16:55 con le stesse regole. Righe vecchie in `varianti.csv` lasciate, con una nota. Copia dei risultati di prima in `dati/p085/prima/`.
* **Controlli rifatti** (16:47-16:48): conteggi identici; i quattro controlli passano (niente futuro su 20 date: differenza 0). Il controllo "niente futuro" non poteva vedere questo difetto: taglia per data, e la data era quella sbagliata.

## Lettura aggiunta dopo aver visto i rendimenti
29. **Segnali da soli**: con la soglia di 0,10 per valuta un segnale piccolo scambia poco o mai (C2 mai). Si riportano tutti e due i conti: con la soglia (lettura 22, `serie_segnali_A.csv.gz`) e senza (`serie_segnali_A_senza_soglia.csv.gz`). I legami fra i segnali si misurano sui conti senza soglia. Non cambia le tre versioni.
