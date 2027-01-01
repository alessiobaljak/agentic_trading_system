# Prova 338: i ricavi mensili dei fornitori di Taiwan

Regole scritte il 1° gennaio 2027, prima di ogni calcolo di rendimento. Periodo: solo 2016-2024.

## Perché dovrebbe funzionare
Dato mai usato. Ogni società quotata a Taiwan deve pubblicare il ricavo di ogni mese entro il giorno 10 del mese dopo. Molte fabbricano pezzi e prodotti per società americane di elettronica e semiconduttori: i loro ricavi anticipano di settimane quelli dei clienti, che arrivano solo con i conti trimestrali. Il dato è pubblico ma in cinese e sparso: chi paga è chi guarda solo i conti americani.

Fonti: Cohen e Frazzini, «Economic Links and Predictable Returns» (Journal of Finance 2008: l'informazione dei soci in affari arriva in ritardo nei prezzi); Lu e Xin, «Mandatory Monthly Sales Disclosure and the Information Content of Earnings» (2024, sulle società di Taiwan). Non ho trovato uno studio che provi proprio il passaggio Taiwan → azioni americane: è un'idea mia appoggiata al primo studio.

Parenti (solo i nomi): 246 (il fornitore segue in ritardo il grande cliente dichiarato nei bilanci), 270 (settori clienti e fornitori). Domanda diversa: ricavi mensili esteri, non rendimenti di società americane collegate.

## Dati
* Riepiloghi mensili della borsa di Taiwan, gratuiti, senza registrazione: `https://mopsov.twse.com.tw/nas/t21/{sii|otc}/t21sc03_{anno-1911}_{mese}_0.html` (e `_1` per le società estere), testo in codifica big5. Controllato il 1° gennaio 2027: rispondono 102/1, 105/1 e 113/12. **Il sito risponde 307 se le richieste sono ravvicinate**: una ogni 15-30 secondi, con ritentativi; circa 600 pagine, alcune ore. Si scarica da gennaio 2013 a novembre 2024.
* La pagina mostra il valore di oggi: eventuali correzioni successive non si vedono (limite, da scrivere nel rapporto).
* Ricavi trimestrali americani: `stock/ricerca/dati/conti/`, usati solo dopo la data di deposito; dove mancano, le voci dei ricavi dai dati XBRL pubblici della SEC. Codice di settore della società (SIC) dalla SEC.
* Prezzi `barre_tutte.parquet`, legame `legame_tutte.parquet` con `attacca_serie()`, `correggi()` di `rettifiche.py` (`stock/README.md`).
* Fermarsi se: meno dell'80% dei mesi scaricato, o in media meno di 60 società americane con un segnale al mese nel 2016-2024 (si conta prima dei rendimenti).

## Universo
Società americane con SIC 3570-3579, 3660-3679, 3690-3699, 5045 o 5065, fra le 1.500 azioni più scambiate nei 60 giorni prima, prezzo almeno 5 $. Niente fondi, niente titoli di prova della borsa.

## Il legame (solo dati passati, rifatto ogni mese)
Per ogni società americana: la crescita sull'anno prima dei ricavi degli ultimi 12 trimestri già depositati (minimo 8). Per ogni società di Taiwan: la stessa crescita sugli stessi mesi di calendario (somma dei tre mesi che finiscono con la chiusura del trimestre americano). Fornitori collegati: le 10 società di Taiwan con la correlazione più alta, solo se almeno 0,50. Meno di 3 collegate: la società americana non ha segnale quel mese.

## Segnale (noto il 13 del mese)
Per ogni collegata: crescita sull'anno prima dell'ultimo mese pubblicato, meno la media della stessa crescita nei 12 mesi precedenti (tagliata fra -1 e +1). Segnale = mediana fra le collegate.

## Entrata, uscita, quote
* Ribilancio alla chiusura (asta) della prima seduta di New York dal giorno 13 del mese; a febbraio dal giorno 18 (capodanno lunare). Si tiene fino al ribilancio dopo.
* Comprate le 15 con il segnale più alto, vendute le 15 più basse: 100% comprato e 100% venduto, parti uguali; le due gambe tornano al peso ogni mese.
* Spese: come `stock/README.md` (aste senza scarto, tasse SEC e FINRA, 0,0043 $ per azione per lato, prestito 3% sui venduti, dividendi). Accanto, solo come informazione: scarto 0,05% per lato, prestito zero e al 15%.

## Versioni (tre)
* **V1 (fissata)**: 15 + 15, legame per correlazione, come sopra.
* V2: legame senza società: segnale comune per gruppo di settore (la mediana delle società di Taiwan del gruppo semiconduttori, computer, comunicazioni, componenti), applicato alle americane del gruppo corrispondente; comprate le 15 e vendute le 15.
* V3: come V1, comprate le 15 più alte e venduto SOXX al posto delle 15 più basse.

## Il conto a mente
12 ribilanci l'anno su 30 titoli. Se rende metà dello studio dei clienti (circa 0,7% al mese su 100% + 100%): 8% l'anno, meno 3% di prestito e circa 1% di spese, più 2% di interessi: circa 6%. **Sotto la borsa in un anno medio**: arriva alla borsa solo se il legame con Taiwan rende il doppio di quanto suppongo (1,3% al mese). Per questo è in fondo alla fila. Non tiene la borsa, quindi può guadagnare anche quando scende.

## Lettura (scritta prima)
Passa se la V1, tutte insieme:
1. rende più dello SPY degli stessi giorni (2016-2024) con una discesa peggiore non superiore;
2. ha le due probabilità di battere lo SPY almeno 0,80, con `stock/ricerca/prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`;
3. segnale rimescolato: 100 giri, in ogni mese i segnali sono mescolati fra le società; il criterio del punto 1 passa al massimo in 5 giri. Accanto, la posizione del guadagno vero fra i 100.

**Esame intero (obbligatorio, `stock/ricerca/giudizio.py`)**: nessun anno del 2016-2024 in perdita (oltre gli interessi), t robusto da 3, probabilità da 0,80.

Con 10.000 $: circa 667 $ per posizione; le vendite vogliono quote intere: il ricercatore salta i titoli più cari della quota (si passa al successivo) e riporta quanto è venduta davvero la gamba.

## Secondo periodo (2025-2026)
Solo dopo esame e revisione, stesso codice: la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la fa fallire
Il mercato legge già i ricavi di Taiwan (i grandi nomi sono seguiti); correlazioni fra ricavi che sono solo il ciclo comune del settore; pochi mesi e titoli molto legati fra loro, quindi un anno in perdita è facile.

## Nota della sessione (1° gennaio 2027, prima di ogni rendimento)
Cambia solo la fonte dei ricavi. Il sito della borsa di Taiwan vieta gli scarichi automatici (`robots.txt`), quindi non si usa. Gli stessi ricavi mensili si prendono da FinMind, una raccolta pubblica che ammette le richieste automatiche senza registrazione (al massimo 300 l'ora):
* `scarica.py`, una richiesta ogni 15 secondi, le società dell'elettronica della borsa principale e del mercato OTC, da gennaio 2013 a novembre 2024: `dati/p338/societa.csv` e `dati/p338/ricavi/{codice}.csv` (`revenue_year` e `revenue_month` = il mese del ricavo; `date` = il primo del mese in cui si pubblica).
* Il ricercatore parte quando `dati/p338/scarico.log` dice «SCARICO COMPLETO», e prima dei rendimenti scrive quante società uscite dalla borsa di Taiwan ci sono: se mancano, lo dice fra i limiti.
* **Solo società di Taiwan dell'elettronica** (le undici categorie di settore scritte in `scarica.py`, circa 1.060 su 2.176): sono quelle che possono rifornire le società americane di questa prova, e la quota gratuita della fonte è quasi sempre piena (18 società in 35 minuti). Le correlazioni con alimentari, banche o edilizia non sarebbero legami di fornitura.
* Il segnale resta noto il 13 del mese: la data di pubblicazione vera non si usa.
