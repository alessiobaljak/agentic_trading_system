# Prova 322: i titoli nominati nelle stesse notizie. Chi si muove tardi

Scritta da strategy-scout-azioni il 1° gennaio 2027, prima di ogni rendimento. Regole: `stock/README.md`, `stock/VAULT.md`.

## Perché dovrebbe funzionare
Quando due società compaiono nella stessa notizia c'è un legame fra loro (concorrenti, cliente e fornitore, stessa causa, stesso cambiamento) che spesso non sta in nessuna classificazione. Se oggi si muovono le collegate, molti
non ci pensano subito e il titolo segue nei giorni dopo. Paga chi guarda un titolo alla volta e vende o compra al prezzo vecchio. Il dato nuovo per la ricerca è il legame ricavato da chi è nominato insieme a chi.

Fonti:
* Scherbina e Schlusche, «Economic Linkages Inferred from News Stories and the Predictability of Stock Returns» (American Enterprise Institute, 2016; SSRN 2363436): la media dei titoli collegati dalle notizie anticipa il titolo a un
  giorno, una settimana e un mese, anche tolte le coppie cliente e fornitore.
* Ge, Li e Zheng, «Diamond cuts diamond: news co-mention momentum spillover prevails in China» (Journal of Banking and Finance): 1,29% al mese fra comprati e venduti, in Cina.
* Li Guo, «News Co-Occurrence, Attention Spillover and Return Predictability» (convegno EFMA 2019): 0,68% al mese di sovrarendimento su titoli americani (segnale diverso: la rete delle notizie).
I numeri di guadagno dello studio di Scherbina e Schlusche non sono stati letti (pagina non raggiungibile): il conto a mente usa quelli degli altri due.

Parenti nel registro, con domanda diversa: 269 (legami dagli analisti), 246 (cliente e fornitore), 214 (stessa sede), 276 (ricavi per settore), 139 (notizie vecchie, stesso archivio ma altro segnale). Qui il legame nasce dalle notizie.

## Dati e disponibilità
* Notizie: archivio pubblico FNSPID su Hugging Face, `Zihan1004/FNSPID`, file `Stock_news/nasdaq_exteral_data.csv` (23,2 GB; colonne data, titolo, simbolo, indirizzo). Controllato il 1° gennaio 2027: risponde anche a pezzi.
  Si legge a pezzi e si tengono solo data, simbolo e indirizzo. Se la prova 139 ha già le colonne salvate, si riusa lo scarico.
* Conteggio di prova, solo casi, su 30 pezzi a caso (circa lo 0,5% del file, 12.832 righe fino a tutto il 2024): 62 simboli, 60 indirizzi compaiono sotto più di un simbolo. Righe per anno nel campione: 2016 748, 2018 847, 2020 906, 2022 2.077, 2023 3.984.
* Difetti da dichiarare: l'ora quasi sempre manca (conta solo il giorno); le notizie vecchie sono meno (la raccolta si ferma dopo un certo numero di pagine per titolo); mancano in parte le società uscite dalla borsa; l'archivio finisce
  intorno a gennaio 2024. Le notizie di Alpaca, provate lo stesso giorno, non restituiscono niente per il 2015-2024: non si usano.
* Prezzi e società: `ricerca/dati/barre_tutte.parquet`, `ricerca/dati/legame_tutte.parquet`, `correggi()` di `ricerca/rettifiche.py`; barre a volume zero buttate. Settore: codice SIC della SEC.

## Controlli dei dati prima di ogni rendimento (se falliscono ci si ferma)
1. In ogni mese dal gennaio 2016 al dicembre 2024 almeno 300 titoli dell'universo hanno almeno un collegato.
2. Su 50 coppie prese a caso, almeno 40 compaiono davvero insieme nell'articolo (titolo o testo), non per un errore di raccolta.
3. Si dice quanti titoli dell'universo poi usciti dalla borsa hanno collegati.

## Universo
Azioni ordinarie americane fra le 1.500 per controvalore mediano delle ultime 63 sedute, chiusura di almeno 5 $, esclusi i fondi (elenco proprio). Un nome per società.

## Segnale e ora in cui è noto
* Legami, rifatti a fine mese: si contano gli articoli (un indirizzo = un articolo) degli ultimi 12 mesi di calendario che portano da 2 a 5 simboli; oltre 5 sono elenchi e si buttano. Due titoli sono collegati con almeno 2 articoli in comune.
  I legami valgono dal primo giorno del mese dopo. Per il 2024 si usano le notizie fino a fine 2023 (e quelle dei primi giorni del 2024 se ci sono).
* Segnale: rendimento delle ultime 5 sedute dei collegati, media pesata per il numero di articoli in comune (il rendimento del titolo stesso non entra). Noto alla chiusura dell'ultima seduta della settimana.

## Entrata, uscita, quote, spese
* Ordini all'asta d'apertura della prima seduta della settimana dopo. Uscita allo stesso modo.
* 20 comprati (segnale più alto) e 20 venduti allo scoperto (più basso). Un titolo già dentro resta finché sta fra i primi 60 dal suo lato (meno cambi).
* Ogni lato 90% del conto, pesi uguali (4,5% l'uno, circa 450 $ con 10.000 $), tutte e due le gambe riportate al peso ogni settimana: lordo 180%, sotto il tetto del 200%.
* Allo scoperto solo quote intere: un titolo che costa più della quota si salta e si prende il successivo; si riporta quanto è venduta davvero la gamba. Regola SEC 201: se il titolo è sceso del 10% quel giorno o il precedente, non si vende.
* Spese di `stock/README.md`: commissione 0; in asta scarto 0 ma 0,0043 $ per azione per lato; tasse SEC e FINRA; prestito 3% l'anno sul valore vero; dividendi pagati sui venduti. Interessi solo sui contanti non impiegati, niente sul ricavato dei corti.

## Versioni (tre)
* **V1, fissata:** settimanale, tutti i legami.
* V2: settimanale, solo legami fra titoli con le prime due cifre del codice SIC diverse.
* V3: mensile (segnale sulle ultime 21 sedute, tenuta un mese), tutti i legami.

## Conto a mente
40 posizioni, circa 52 giri di controllo l'anno. Con 0,7-1,3% al mese fra comprati e venduti (studi sopra), per 0,9 di gamba: circa 8-14% l'anno lordo; meno 2,7% di prestito e circa 0,5% di tasse: circa 5-11%, più gli interessi sul poco contante.
Nell'anno medio **non è detto che superi lo SPY**: ci arriva solo se a una settimana l'effetto è più forte che a un mese. In fila: a metà, dopo le idee con più guadagno atteso.
**Anno di borsa in forte calo:** comprati e venduti in pari, la versione fissata non tiene borsa sotto: può chiudere in guadagno.

## Esame (`ricerca/giudizio.py`), sul 2016-2024, tutto obbligatorio
1. Criterio del proprietario: più dello SPY degli stessi giorni (rendimento totale di `ricerca/dati/SPY.csv`), con discesa non peggiore.
2. Due probabilità di battere lo SPY, tutte e due almeno 0,80: Sharpe sopra quello dello SPY, e serie differenza con lo sconto per le versioni. `ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Nessun anno del 2016-2024 in perdita, contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80.
4. Segnale rimescolato: 200 giri in cui ogni mese le liste dei collegati si scambiano a caso fra i titoli che ne hanno (stesso numero di legami, stessi titoli). Il criterio del punto 1 passa al massimo 5 volte su 100.
Si riporta anche: rendimento del puro lato comprato meno il venduto senza spese, e gli anni 2016-2019 a parte (notizie più rade).

## Cosa deve succedere dal 1° gennaio 2025 per passare
Solo dopo esame e PASS del revisore, stesso codice, V1. Legami: le ultime notizie disponibili nell'archivio, tenute ferme (scritto ora; se al momento c'è un archivio pubblico più recente con le stesse colonne si usa quello, deciso prima di guardare i prezzi).
Passa se rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la fa fallire
Effetto sparito dopo la pubblicazione; legami troppo rari negli anni vecchi; il segnale che è solo tendenza di settore (si vede da V2); spese e prestito più grandi del vantaggio; uno degli anni in perdita.

## Nota della sessione (1° gennaio 2027, 03:26 di Zurigo, prima di ogni rendimento; cambia solo quali notizie contano)
* **Perché**: il controllo 2 si è fermato a 28 coppie su 50. Dove l'archivio ha il testo dell'articolo le coppie sono confermate quasi sempre (27 su 28); dove il testo è vuoto non si può controllare. Leggere quelle pagine altrove non è permesso e non si fa.
* **I legami usano solo gli articoli che si possono verificare**, cioè quelli di nasdaq.com (gli unici con il testo). Tutto il resto delle regole resta: da 2 a 5 simboli, ultimi 12 mesi, almeno 2 articoli in comune.
* **I controlli si rifanno su questi soli legami**: il controllo 1 com'è scritto; il controllo 2 su 50 coppie nuove prese a caso (seme 3222), sempre almeno 40. Se uno dei due non passa la prova si chiude come non misurabile, senza altri cambi.
* **Letture chiuse**: valgono quelle proposte in `AMBIGUITA.md` (legami del mese del giorno di segnale; collegati fra tutte le azioni con prezzi; interessi; regola SEC 201 con chiusura e apertura; rimescolato ai prezzi d'apertura delle barre con accanto la V1 agli stessi prezzi). Anche i comprati sono a quote intere,
  perché in asta Alpaca non accetta frazioni: chi costa più della quota si salta e si prende il successivo.
