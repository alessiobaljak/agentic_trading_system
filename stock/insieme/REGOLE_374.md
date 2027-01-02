# Prova 374: le strategie a tempo, intere, in un conto solo che si esegue con 10.000 $

Scritta il 2 gennaio 2027, prima di calcolare qualunque rendimento di questi conti. Richiesta del proprietario: nessun anno in perdita dal 2021 (meglio dal 2018), più dello SPY con discesa non peggiore, eseguibile sul conto demo di Alpaca con 10.000 $.

## 0. Cosa ho già visto (da leggere prima di credere al risultato)
* **La scelta non è alla cieca.** Prima di scrivere ho letto e ristampato il rendimento anno per anno 2016-2024 delle undici strategie su fondi, e mese per mese il 2018 e il 2022. Le quattro della versione A (VIX, 20, 35, 88) sono quelle che in quegli anni non perdono o perdono poco. **Che A non abbia anni in rosso nel 2018-2024 è in buona parte costruito dalla scelta**, non è una scoperta.
* Ho letto i risultati delle prove 224 e 346, compresi «senza ciascuna», e l'apertura 2025-2026 della 224 con il contributo di ogni strategia in quei due anni. **Il 2025-2026 non è pulito.**
* Versioni di conti insieme già provate su queste strategie: 32. Con questa: **35**. L'esame ne conta 3 (`stock/README.md`), ma la migliore di 35 può essere fortuna.
* **2000-2015**: nessuno ha mai calcolato questi conti su quegli anni. Le singole però non sono tutte nuove lì: la 34 (VIX) è stata giudicata sul 2008-2024 e la 35 sul 2000-2024 (le loro versioni sono state scelte anche su quegli anni), la 88 ha riportato il 2002-2015. Io quei loro risultati pre-2016 non li ho aperti.

## 1. Perché dovrebbe funzionare
* Le strategie di calendario e di rimbalzo (20, 35, 88) stanno in mercato pochi giorni: intere e una sopra l'altra usano il conto solo quando hanno un motivo, invece di dormire in una fetta.
* Chi è sempre dentro la borsa perde quando la borsa perde (2018, 2022). La versione A tiene solo chi entra per un segnale: paura (VIX), feste, rimbalzo del Nasdaq, fine mese sui titoli di Stato. Motivi diversi, giorni in parte diversi.
* Tutte le posizioni di A sono comprate, su tre fondi (SPY, QQQ, IEF): niente scoperto, niente aste, niente notte fra azioni.

## 2. Versioni (tre, nessun'altra)
Peso «1,0» = la strategia usa il suo conto intero, come da sola (non una fetta). Posizioni di ognuna esattamente quelle di `posizioni.py`.

| Versione | Chi e quanto | Precedenza quando il conto è pieno (il primo prende tutto il suo) |
|---|---|---|
| **A (fissata)**, quattro a tempo | 88, 35, 20, VIX: 1,0 ciascuna | 88, 35, 20, VIX |
| B, con le altre nello spazio libero | A, più 50, 56, 60, 61, 96, 116, 153 a 1/7 ciascuna | come A; le sette per ultime, insieme, ridotte in proporzione |
| C, le tre rare al limite | 88, 35, 20: 1,9 ciascuna (quando una lavora porta il conto al limite); senza VIX | 88, 35, 20 |

* La precedenza ha un motivo scritto prima: chi lavora pochi giorni perde l'occasione se è tagliato, chi lavora spesso ha altri giorni.
* **Tetto**: somma dei valori assoluti di tutte le posizioni al massimo 1,9 volte il conto (il limite di Alpaca è 2; il decimo è il margine per i movimenti fra un ordine e l'altro).
* Nessun moltiplicatore, nessuno stop, nessuna accensione o spegnimento dal passato.

## 3. Come si esegue (e come si calcola)
* Due momenti: apertura (ordini alle 9:35) e chiusura (alle 15:50), ordini a frazioni validi per il giorno. Il conto di prova usa i prezzi di apertura e di chiusura, con lo scarto.
* **Un ordine su un fondo si manda solo se** il bersaglio (dopo il tetto) è cambiato, oppure la posizione vera se ne è allontanata di oltre 0,05 volte il conto, oppure la somma delle posizioni supera 1,95 (allora tutto torna al bersaglio). Serve anche a non comprare e vendere lo stesso fondo nello stesso giorno: si conta quante volte succede.
* I segnali usano solo dati noti prima dell'ordine, come nelle prove di origine (35: chiusura di ieri, ordine all'apertura; VIX: chiusura dell'altro ieri, ordine alla chiusura; 20 e 88: calendario).
* Capitale 10.000 $. Si riportano ordine più piccolo e mediano, e quanti sotto 1 $ (il minimo di Alpaca: sotto non si mandano).

## 4. Spese
Scarto per lato sul solo scambio netto: 0,02% SPY e QQQ, 0,05% IEF, TLT, GLD, DBC, UUP. Tasse SEC e FINRA sulle vendite. Prestito dei corti 3% l'anno (solo B, corti a quote intere). Debito 6,75% l'anno su 360 giorni sulla parte comprata oltre il 100% tenuta di notte, il ricavato dei corti non lo riduce. Interessi sui contanti (buoni del Tesoro, `ricerca/contanti.py`) su max(0, 1 − comprato). Margine minimo di Alpaca controllato a ogni momento.

## 5. Periodo, parità
* **Giudizio: 4 gennaio 2016 – 31 dicembre 2024**, uguale per versioni e confronti. Niente dopo il 2024.
* Parità prima di ogni rendimento combinato: le posizioni di ogni strategia e le spese delle singole ridanno le serie salvate (correlazione almeno 0,998, rendimento annuo entro 0,5 punti). Se no ci si ferma e si scrive in `AMBIGUITA_374.md`.

## 6. La lettura (scritta prima)
A passa solo se sono vere **tutte e tre**:
1. **SPY**: rendimento annuo composto più alto dello SPY degli stessi giorni, con discesa massima non peggiore;
2. **due probabilità di battere lo SPY almeno 0,80** (`prova_001/esame.py` con `contanti=`, `n_versioni=3`, Sharpe di A, B, C: sullo Sharpe e sulla serie differenza con lo sconto, come nella 224);
3. **esame intero** (`ricerca/giudizio.py`): netto positivo, t robusto da 3, probabilità da 0,80, nessun anno in perdita oltre gli interessi dal 2021; quelli prima si scrivono accanto.

B e C si riportano con le stesse tre condizioni e **non possono prendere il posto di A**. Nessun peso, precedenza, banda o tetto si ritocca dopo i risultati.

## 7. Informazioni (non fermano)
* Anno per anno (netto e oltre gli interessi), mesi in guadagno su 100, mese peggiore, giorni in mercato, esposizione media e massima, spese e debito in punti l'anno, scambi l'anno, scambi e ritorni nello stesso giorno.
* Contro: la migliore delle undici da sola (e alla stessa discesa, moltiplicatore fisso al massimo 2); le undici a 1/11 in un conto solo; le strategie di A a 1/4.
* Spese doppie; ogni ordine una seduta più tardi.
* Il caso, per A: tutte le 330 scelte di 4 fra le 11 con la stessa regola (peso 1,0, tetto 1,9, precedenza a chi ha meno giorni in mercato), percentile di A per Sharpe oltre i contanti e per rendimento annuo; 200 giri (seme 374) con i segnali di 88, 35, 20 e VIX fatti scorrere in tondo di un numero a caso di sedute (almeno 63).
* **Il passato lungo: A, identica, dal 3 gennaio 2000 al 31 dicembre 2015.** Stesse regole delle strategie, sul calendario e sui prezzi lunghi (SPY, QQQ, VIX già in casa; IEF dal 30 luglio 2002: prima la 88 è spenta). Interessi sui contanti dal 2006; prima non abbiamo il dato e valgono zero (a sfavore di A). La 20 ricava le feste dal calendario come nella sua prova, quindi anche le chiusure non previste (settembre 2001, ottobre 2012) contano come feste: si scrive quanto pesano. Si riportano anno per anno, SPY, discesa, anni in rosso. Posizioni ricalcolate: sul 2016-2024 devono essere identiche a quelle di `posizioni.py`.

## 8. Il 2025-2026
Si apre una volta sola, solo per A, solo se passa la sezione 6 e backtest-auditor scrive PASS; lo apre la sessione principale, stesso codice, dal 1° gennaio 2025 all'ultimo mese intero. Passa se: **nessuno dei due anni in perdita (netto), più dello SPY degli stessi giorni, discesa non peggiore**. Periodo già visto dalle singole (e da chi scrive): un esito buono non è una conferma, la conferma è in avanti.

## 9. Consegna e cosa non è verificato
`calcolo_374.py`, `AMBIGUITA_374.md` (prima di ogni rendimento), `RISULTATI_374.md`, `varianti_374.csv`, serie in `risultati_374/`.
Da controllare prima degli ordini veri (non li cambia il calcolo): che Alpaca accetti frazioni su tutti e tre i fondi con leva; il limite sugli acquisti e vendite nello stesso giorno per conti sotto 25.000 $; la differenza fra il prezzo delle 9:35 e delle 15:50 e apertura e chiusura.

## Nota della sessione (2 gennaio 2027, dopo la revisione e prima di aprire il 2025-2026)
* Il revisore ha scritto PASS (`../revisioni/2027-01-02-prova-374.md`): il 2025-2026 si apre adesso, una volta sola, solo A, **stesso codice**, con il criterio della sezione 8 parola per parola: nessuno dei due anni in perdita (netto), più dello SPY degli stessi giorni, discesa non peggiore.
* **Periodo**: dal 2 gennaio 2025 al 30 novembre 2026, l'ultimo mese intero dei dati già in casa (gli stessi dell'apertura della 224). Accanto, come informazione, fino all'11 dicembre 2026, ultimo giorno dei dati in casa.
* **VIX**: la sezione 3 dice «chiusura dell'altro ieri»; il codice, come la prova d'origine, usa la chiusura del giorno di borsa prima dell'ordine. Vale il codice, che è quello giudicato e rivisto; il testo era impreciso.
* **Finestra delle feste a cavallo della fine dei dati** (Natale 2024 saltato, Medio 1 del revisore): nel 2025-2026 le finestre si costruiscono sul calendario completo, e quella di Natale 2024 che finisce nel gennaio 2025 vale com'è nella regola. Si riporta quanto pesa.
* Accanto, senza decidere: gli ordini alle ore vere (9:35 e 15:50), spese doppie, ogni strategia da sola, la 224 negli stessi giorni, mese per mese.
