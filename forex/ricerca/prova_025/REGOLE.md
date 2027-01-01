# Prova 025: andare contro la folla degli speculatori, verificata su anni mai visti (2000-2015)

Scritta il 1° gennaio 2027 dalla sessione principale, prima di ogni calcolo su quegli anni. **Detto subito**: la regola è la versione B della prova 23, scelta **dopo** averne visto il 2016-2024. Per questo il 2016-2024 non vale più come prova per lei. Qui la si prova, senza cambiare niente, su sedici anni che nessuna prova del forex ha mai guardato. Una versione sola.

## Perché dovrebbe funzionare
Quando gli speculatori sono tutti dalla stessa parte, non resta quasi nessuno che possa ancora spingere il prezzo in quel verso; chi deve chiudere per ultimo paga chi aspetta. Fonte: Tornell e Yuan, Journal of Futures Markets 32(2), 2012. Contro: Mulligan e Steenkamp, banca centrale della Nuova Zelanda, 2018.

## Dati
* **Posizioni**: ente americano dei contratti a termine, `https://publicreporting.cftc.gov/resource/6dca-aqww.json`, gli stessi campi e codici delle regole della prova 23 (euro 099741, sterlina 096742, yen 097741, franco 092741, dollaro canadese 090741, australiano 232741, neozelandese 112741). Rapporti dal 1996 al 31 dicembre 2015: la data massima sta sempre nella domanda. Il codice 099741 prima del 1999 è un'altra valuta: i rapporti dell'euro si usano solo dal 1999.
* **Prezzi**: cambi di riferimento della Banca centrale europea (un prezzo al giorno, alle 14:15 di Francoforte), `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip`, dal 1999 al 31 dicembre 2015, tagliati appena letti. Ogni coppia si ricava dai cambi contro euro. Sono prezzi di mezzo.
* **Tassi**: tassi ufficiali della Banca dei regolamenti internazionali, stessa fonte di `prepara_tabelle.tassi`, 1999-2015, usati dal giorno dopo. Euro: tasso principale fino a ottobre 2008, poi tasso sui depositi. Yen senza tasso obiettivo (2001-2006 e dal 2013): 0%. Un altro buco si riempie con l'ultimo valore e si scrive.

## La regola (identica alla versione B della prova 23)
* n = (comprati meno venduti) degli speculatori diviso per i contratti aperti; per il dollaro, meno la media delle n delle altre valute presenti (almeno cinque).
* Posto = quota dei 155 rapporti precedenti con n più bassa di quella di oggi. Una valuta senza 155 rapporti precedenti non dà segnale.
* **Valuta −1 se il posto è almeno 0,90; +1 se è al massimo 0,10; altrimenti 0.** La coppia vale prima valuta meno seconda: si compra se positivo, si vende se negativo, peso 1 o 2.
* Le 28 coppie fra USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD. Esposizione totale 3 volte il conto divisa in proporzione al peso, mai più di 1 volta il conto su una coppia; nessun segnale, conto fermo.
* La fotografia è del martedì ed esce il venerdì: si scambia al cambio del **martedì dopo** (se manca, al primo giorno dopo) e si tiene fino al martedì successivo. Si scambia solo la differenza con le posizioni già aperte. Rapporti dal 1° gennaio 2000 (da allora escono ogni settimana; prima ogni due). Chiusura del governo americano dell'ottobre 2013 (rapporti usciti in ritardo): fuori dal 1° ottobre al 5 novembre 2013. Le altre interruzioni ufficiali che si trovano si aggiungono, mai si tolgono.
* Nessuna protezione, nessun obiettivo. Valore del conto ogni giorno al cambio di riferimento.

## Spese (prudenti: in quegli anni non sono misurate)
* Differenza fra i prezzi: **due volte** la media 2016-2024 di `spese.differenza` della coppia alle 8:00 di New York dal lunedì al venerdì; mezza a ogni ordine, sul valore scambiato (i prezzi sono di mezzo). Scarto: due volte `spese.scarto`.
* Interessi: differenza fra i due tassi meno 0,75% l'anno in tutti e due i versi, per i giorni di calendario tenuti, su 360. Accanto, senza decidere: margine 1,5%.

## Cosa deve succedere (scritto prima)
Serie giornaliera dal 1° gennaio 2000 al 31 dicembre 2015 su tutti i giorni da lunedì a venerdì, 0 nei giorni fermi. È **confermata** solo se tutte e quattro:
1. guadagno netto positivo dopo tutte le spese;
2. rapporto fra guadagno e oscillazione (Sharpe annuo su 260 giorni) almeno **0,33**;
3. al massimo **4 anni in perdita su 16**;
4. t robusto almeno **2** (`esame.giorni_efficaci`, 20 ritardi).
Se ne manca anche una sola: **non confermata**, e l'idea si chiude: niente ritocchi.
Se è confermata va dal revisore. Non entra nel paper da sola: nel 2016-2024 non passa l'esame, quindi dopo il revisore decide il proprietario, con i numeri davanti.

## Accanto, senza decidere
Ogni anno; mesi in guadagno su 100; il guadagno diviso fra cambio, interessi e spese; il guadagno per valuta; le due metà 2000-2007 e 2008-2015; i giorni peggiori (ottobre 2008, 15 gennaio 2015 con il franco); un segnale con i posti mescolati a caso fra le settimane (200 giri, seme fisso): in quanti giri fa meglio della regola.

## Cosa la fa fallire
Un rapporto usato prima che fosse pubblico; una valuta con meno di 155 rapporti che dà segnale; il guadagno tutto in una valuta o in un anno.
