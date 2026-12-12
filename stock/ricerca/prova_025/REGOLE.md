# Prova 25: i cambiamenti nel testo dei bilanci annuali («prezzi pigri») (regole scritte prima del calcolo, 12 dicembre 2026)

## Idea e fonte
Le imprese che cambiano poco il testo del bilancio annuale (modulo 10-K) rispetto all'anno prima hanno poche notizie nuove; quelle che lo cambiano (soprattutto nei fattori di rischio e nella
discussione della direzione) spesso nascondono notizie cattive, e gli investitori non leggono 100 pagine di differenze. Studio: Cohen, Malloy e Nguyen 2020, «Lazy Prices», *Journal of Finance*
75(3): comprate le imprese che non cambiano il testo, vendute quelle che lo cambiano, il lungo-corto rende circa 30-50 punti base al mese (4-6% l'anno) e più nelle misure più nette. Altri studi:
Brown e Tucker 2011 *JAR* (cambi della discussione della direzione); Loughran e McDonald 2011 *JF* (lista di parole negative per i bilanci); Hoberg e Phillips 2016 *JPE*. Chi perde: chi non legge
le differenze. È una lettura del testo fatta da un programma, senza modelli linguistici e senza guardare i prezzi (nessun problema di date di addestramento). Mai provato nel registro (cercato: «testo», «Lazy», «Cohen», «Loughran»: nessuno).
Stima nostra, non misura: 6-12% l'anno se regge (i 188 punti base sono il caso migliore dello studio), probabilità 0,10 (il premio è su dati fino al 2014, e gli studi dopo di lui lo vedono più debole).

## Dati e peso
10-K principali (HTML) delle 1.472 società dell'universo 500 più i CIK nuovi della prova 23(a) se già fatti, depositati **2015-2024** (il 2015 serve come anno prima del 2016): circa 9-10 documenti per società,
**circa 13.000 documenti da scaricare, 0,5-3 MB ciascuno, circa 15-20 GB**; da **verificare** con 20 documenti a caso prima. Indirizzo di ogni documento: da `data.sec.gov/submissions/CIK##########.json`
(campi `accessionNumber`, `primaryDocument`, `form`, `filingDate`; le 1.292 società di `p22_sec` hanno già la lista dei moduli, ma senza `primaryDocument`: si riscarica, circa 3.500 chiamate) e
`https://www.sec.gov/Archives/edgar/data/<CIK>/<numero senza trattini>/<documento>`. Intestazione generica `ricerca-azioni/1.0`, al massimo 2 richieste al secondo (circa 2 ore); il 12 dicembre `www.sec.gov` risponde 403 a questo indirizzo,
per cui lo scaricamento parte quando il blocco è sciolto, con ripresa dai file salvati. Non si conserva l'HTML: per ogni documento si salva solo, già ripulito (tolti tag, tabelle numeriche e voci di indice), il conteggio delle parole del
testo intero e delle voci 1A (fattori di rischio) e 7 (discussione della direzione), cercando i titoli «Item 1A» e «Item 7» in modo fisso (regola scritta nel codice e provata a campione di 50 documenti; il documento in cui la voce non si trova non ha il segnale di quella voce: si scrive quanti). Circa 300 MB tenuti.
Lista di parole negative: `Loughran-McDonald_MasterDictionary` (Notre Dame, `sraf.nd.edu`, libera per la ricerca; si scrive la versione e la data di scaricamento). Prezzi, universo e SPY: come la 18. Il 10-K e quello dell'anno prima sono accoppiati per CIK e per
periodo (distanza 365 ± 45 giorni); senza il precedente nessun segnale. Si usa solo il testo del documento come depositato alla data `filingDate` (nessuna versione corretta dopo: i 10-K/A non contano).
**Regola d'oro**: il segnale entra alla chiusura del primo giorno di borsa dopo `filingDate`; si guadagna dal giorno dopo.

## Segnali (definiti ora)
Testo = parole minuscole di sole lettere, almeno 3 lettere, senza le 100 parole più frequenti del 2015-2024 (calcolate una volta sola sui dati dello sviluppo). Peso tf-idf: idf calcolato sui documenti dell'anno fiscale dello stesso anno.
* **COSENO_TUTTO**: coseno fra il vettore tf-idf del 10-K e quello dell'anno prima (alto = poco cambiato = comprato).
* **JACCARD_TUTTO**: |parole in comune| / |parole totali| dei due insiemi di parole (alto = comprato).
* **COSENO_RISCHI**: coseno solo sulla voce 1A.
* **COSENO_MDA**: coseno solo sulla voce 7.
* **TONO_NEG**: −(quota di parole della lista negativa nel 10-K nuovo − la stessa quota nel precedente) (meno negatività nuova = comprato).
Il segnale vale per H giorni di borsa dal deposito (H = 63 o 126, anche tenuta); classifica ogni giorno fra i titoli con segnale valido, minimo 50 titoli.

## Come si opera e varianti
Come la prova 18: quota 10% o 20% per lato, in pari (lato corto = il basso, prestito 3%) o SPY, portafogli sovrapposti, entrata e uscita all'asta di chiusura, costi 0,02% sulle 100 più scambiate, 0,05% sulle altre, 0,01% su SPY,
tassa SEC 0,00206% sulle vendite. **40 varianti in 4 famiglie** (`griglia.py`, `python3 -I stock/ricerca/prova_025/griglia.py`): testo intero 16 (coseno e Jaccard), fattori di rischio 8, discussione della direzione 8, tono negativo 8; ognuna 5 segnali × validità 63/126 × quota 10/20% × in pari/SPY. Tutte in `varianti.csv`.
Attenzione al calendario: i 10-K si concentrano a febbraio-marzo; i giorni di giugno-dicembre hanno meno titoli con segnale fresco (validità 63) e possono restare senza posizione; si contano i giorni.

## L'esame (come la prova 18)
`prova_001/esame.py` e `prova_018/conto.py`: **N = 40**, famiglie con `gruppi` (taglio 0,5), V simmetrica e settimane efficaci; candidata solo se probabilità con sconto almeno 0,80, ogni anno 2016-2024 positivo, t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con
probabilità 0,80. Accanto, non ufficiale: Sharpe senza costi, costo al giorno, correlazione con le candidate delle prove 18, 21-24. Le candidate vanno a backtest-auditor, poi il periodo chiuso una volta sola.

## Periodo chiuso
Calcolo e giudizio al 31 dicembre 2024; nessun 10-K depositato dopo si scarica. Se la prova passa esame e revisione: 10-K depositati dal 1° gennaio 2025 di tutte le società dell'universo di allora (anche entrate dopo), prezzi Alpaca 2025-oggi, SPY, lo stesso codice e la stessa lista di parole. Condizioni scritte ora: rendimento netto positivo, Sharpe almeno metà dello sviluppo, discesa più grande non oltre 1,5 volte, batte lo SPY.

## Limiti dichiarati prima
Solo società con CIK; il ritrovamento delle voci 1A e 7 è con regole fisse e sbaglia in una parte dei documenti; i documenti vecchi hanno una lingua più simile fra un anno e l'altro (la correzione è l'idf dell'anno e il confronto fra pari anni); società con anno fiscale cambiato non hanno il precedente.
