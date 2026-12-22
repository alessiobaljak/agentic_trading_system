# Prova 130: le revisioni delle stime degli analisti (archivio settimanale DoltHub), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Chan, Jegadeesh e Lakonishok 1996 (*JF*); Gleason e Lee 2003 (*Accounting Review*): dopo che gli analisti alzano le stime il prezzo continua per mesi, perché le revisioni arrivano a piccoli passi e il mercato le assorbe piano. Il classement di Zacks, usato dai privati, è la versione da forum (i numeri pubblicati da Zacks non sono una prova). Dato mai usato: la 107 si è fermata perché i dati degli analisti si pagavano; questo archivio è gratuito. Dichiarato: la 46 conteneva il segnale «AnalystRevision» degli studi (portafogli già fatti da altri, lungo-corto) e il blocco dei 212 non ha dato promosse; qui cambiano dati, universo comprabile, frequenza e forma solo lungo.

## Dati (provati il 22 dicembre: rispondono; guardate solo righe d'esempio)
* `https://www.dolthub.com/api/v1alpha1/post-no-preference/earnings/master?q=...`: tabelle `eps_estimate` (fotografie circa settimanali dal 26/10/2017, circa 3.600 simboli, anche poi usciti) e `rank_score` (voto tipo Zacks). Si interroga **per data** (più simbolo maggiore dell'ultimo letto), 1.000 righe per richiesta; le date si elencano da un simbolo sempre presente. Una fotografia al mese più quella di 4 e 13 settimane prima: circa 3.000-5.000 richieste, una ogni 2 secondi.
* **Primo passo obbligatorio, prima di ogni rendimento**: con la storia dei salvataggi (`dolt_log`, `dolt_history_eps_estimate`, o clonando l'archivio) controllare che 20 fotografie a caso del 2018-2024 siano state salvate entro 10 giorni dalla loro data. Se l'archivio è stato riempito dopo, o corretto, la prova si ferma «dato non verificabile».
* Frazionamenti: tabella `split` di `post-no-preference/stocks` e Alpaca; un titolo con frazionamento nella finestra si salta.
* Prezzi Alpaca giornalieri. Buchi nelle fotografie: se manca quella del mese si tiene il portafoglio.

## Segnale
* Revisione(k) = (stima «Current Year» di oggi - stima di k settimane prima) / prezzo alla fotografia, solo se `period_end_date` è lo stesso e gli analisti sono almeno 3.
* Universo: 1.000 azioni più scambiate del mese prima (fondi quotati esclusi). Prima fotografia di ogni mese; ordine alla chiusura del secondo giorno di borsa dopo la data.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | le 50 con revisione a 13 settimane più alta, pesi uguali, 100% |
| V2 | 100% SPY + 50% le 50 più alte - 50% le 50 più basse |
| V3 | voto «Strong Buy» e momentum «A», al massimo 50 (le più scambiate), 100% |
| V4 | come V1 con revisione a 4 settimane |
| V5 | V1 al 150% |
| V6 | le 50 più alte - le 50 più basse, 100% per lato, in pari |

Costi per lato: 0,02% sulle 100 più scambiate, 0,05% sulle altre; controllo con il doppio. Corti solo se prestabili oggi su Alpaca (limite dichiarato).

## Controlli
200 portafogli a caso di 50 titoli dallo stesso universo; la stessa regola ritardata di un mese; V1 contro l'universo a pesi uguali.

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/1/2018 (il dato non esiste prima: 2016 e 2017 mancano, 7 anni, va scritto accanto al verdetto) - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 **o, per questa prova, dal primo mese con dati (2018)**. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V1**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.
