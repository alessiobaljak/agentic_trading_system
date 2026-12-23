# Prova 153: titoli di Stato di fine mese sopra uno SPY sempre investito (23 dicembre 2026)

## Riepilogo
**La lettura fissata nelle regole risulta «interessante»; l'esame comune non passa.** Versione fissata V1 (IEF 100% a debito da T−3 a T0),
2016-2024: conto **16,12% l'anno contro 14,41% dello SPY**, discesa peggiore **−32,7% contro −33,7%**. La parte aggiunta vale +1,5 punti
l'anno (somma dei giorni; +1,7 sul rendimento composto), dopo 0,89 di interessi e 0,51 di costi; nel 2003-2015 +1,0 punti. Il controllo
spostato (V6) perde 1,1 punti l'anno.

**Cosa può sbagliare, in cima**
* L'aggiunta è piccola e la sua prova statistica è debole: t robusto della serie «conto meno SPY» **1,96** nel 2016-2024 e **1,37** nel
  2003-2015 (misura mia, accanto). Il resto del guadagno è lo SPY.
* L'esame non passa: 2018 e 2022 negativi (perde lo SPY), t robusto 2,75 (2,43 con il tetto ai giorni veri), probabilità di battere lo
  SPY 0,60 (0,59 con il tetto) contro lo 0,80 richiesto.
* Il margine sulla discesa è di 1 punto.
* La leva di notte supera 2 in 91 notti (massimo 2,05): è la deriva dei prezzi a quote ferme. All'ingresso la V1 usa tutto il margine
  possibile (200% esatto): sul demo un ordine di quella misura può essere rifiutato.
* Segnale e 2016-2024 erano già visti (88). Il 2025-2026 non è stato calcolato.

## La prova come è scritta (citata) e scala di tempo
«SPY sempre al 100% del conto. Alla chiusura di T−3 si aggiunge la parte in titoli di Stato, alla chiusura di T0 si toglie. Quote riportate
ai pesi solo in quei due momenti.» «Versione fissata ora: V1.» «Interessante solo se V1 passa il criterio nel 2016-2024, la parte aggiunta è
positiva al netto del debito anche nel 2003-2015, e V6 non guadagna.» Scala: giorni di borsa, ordini alla chiusura, conto su 252 giorni.

## Implementazione
`scarica.py`, `controllo_dati.py`, `prova.py`, `verifiche_prova153.py` (8 su 8 passate), letture in `AMBIGUITA.md` (scritte prima),
dati in `VERIFICA.md`. Calendario importato dalla 88 (la sua V3 torna a meno di 1e-16). Commit di partenza 6207cd2; codice non committato.

## Varianti provate: 6, nessuna fallita (`varianti.csv`)

## Risultati 2016-2024 (2.264 giorni, 108 finestre, 216 ordini). SPY: 14,41% l'anno, discesa −33,7%, Sharpe oltre i contanti 0,73
| V | conto l'anno | discesa | Sharpe | t robusto / con tetto | prob. battere SPY / con tetto | aggiunta l'anno | interessi / costi l'anno | criterio | anni negativi (oltre i contanti) |
|---|---|---|---|---|---|---|---|---|---|
| **V1** IEF 100% | 16,12% | −32,7% | 0,81 | 2,75 / 2,43 | 0,60 / 0,59 | +1,52 | 0,89 / 0,51 | sì | 2018, 2022 |
| V2 TLT 45% | 15,97% | −32,9% | 0,81 | 2,74 / 2,42 | 0,59 / 0,58 | +1,37 | 0,40 / 0,23 | sì | 2018, 2022 |
| V3 TYD 33%, SPY 67% | 15,70% | −31,4% | 0,81 | 2,74 / 2,43 | 0,60 / 0,59 | +1,04 | 0 / 0,57 | sì | 2018, 2022 |
| V4 TYD 33% a debito | 16,28% | −32,6% | 0,82 | 2,78 / 2,45 | 0,61 / 0,60 | +1,65 | 0,29 / 0,41 | sì | 2018, 2022 |
| V5 IEF, T−5 | 15,30% | −31,9% | 0,77 | 2,63 / 2,31 | 0,55 / 0,54 | +0,80 | 1,64 / 0,51 | sì | 2018, 2022 |
| V6 controllo, +10 giorni | 13,09% | −34,9% | 0,66 | 2,15 / 1,98 | 0,41 / 0,41 | −1,12 | 0,92 / 0,51 | no | 2018, 2022 |

La «probabilità che non sia fortuna» dell'esame è 0,996-0,997 per V1-V5, ma è quasi tutta dello SPY. Nessuna variante passa l'esame.

### 2003-2015 (accanto; V3 e V4 dal 17/4/2009, SPY sugli stessi giorni)
| V | conto / SPY l'anno | discesa conto / SPY | aggiunta l'anno | criterio |
|---|---|---|---|---|
| V1 | 9,88% / 8,80% | −54,3% / −55,2% | +0,96 | sì |
| V2 | 10,37% / 8,80% | −55,2% / −55,2% | +1,40 | sì |
| V3 | 17,42% / 15,99% | −18,8% / −18,6% | +1,13 | no (discesa di 0,16 punti peggiore) |
| V4 | 17,93% / 15,99% | −18,4% / −18,6% | +1,64 | sì |
| V5 | 9,53% / 8,80% | −55,7% / −55,2% | +0,61 | no |
| V6 | 8,39% / 8,80% | −56,3% / −55,2% | −0,41 | no |

## V1 per anno (rendimento sul conto; «aggiunta» = conto meno SPY composti, punti)
| Anno | V1 | SPY | aggiunta | Anno | V1 | SPY | aggiunta |
|---|---|---|---|---|---|---|---|
| 2003 | 27,1% | 28,2% | −1,1 | 2014 | 14,8% | 13,5% | +1,3 |
| 2004 | 9,5% | 10,7% | −1,3 | 2015 | 1,4% | 1,2% | +0,2 |
| 2005 | 5,5% | 4,8% | +0,7 | 2016 | 15,0% | 12,0% | +3,0 |
| 2006 | 16,2% | 15,9% | +0,3 | 2017 | 21,2% | 21,7% | −0,5 |
| 2007 | 8,0% | 5,2% | +2,8 | 2018 | −2,6% | −4,6% | +2,0 |
| 2008 | −34,2% | −36,8% | +2,6 | 2019 | 34,0% | 31,2% | +2,8 |
| 2009 | 24,6% | 26,4% | −1,7 | 2020 | 21,6% | 18,3% | +3,3 |
| 2010 | 20,2% | 15,1% | +5,2 | 2021 | 27,9% | 28,7% | −0,8 |
| 2011 | 3,2% | 1,9% | +1,3 | 2022 | −15,8% | −18,2% | +2,4 |
| 2012 | 19,0% | 16,0% | +3,0 | 2023 | 26,2% | 26,2% | −0,0 |
| 2013 | 31,0% | 32,3% | −1,3 | 2024 | 27,3% | 24,9% | +2,4 |

Debito della V1: 45-53 giorni di calendario l'anno (media 47; V5: 88; V3: nessuno), interessi 0,84-0,99% l'anno, costi 0,50-0,51%.

## Variante migliore e sensibilità alle vicine
La migliore per rendimento è V4 (16,28%), di poco sopra la V1; la versione fissata resta V1. V1, V2 e V4 sono quasi uguali; con la finestra
di 5 giorni (V5) l'aggiunta si dimezza (+0,80) perché il debito raddoppia.

## Misure accanto (non decidono)
| Misura | 2016-2024 | 2003-2015 |
|---|---|---|
| Tasso del debito a cui V1 pareggia con lo SPY (regola: 6,75%) | **18,0%** | 14,3% |
| Idem V2 / V4 / V5 | 29,6% / 44,1% / 9,9% | 30,8% / 44,4% / 9,5% |
| Idem V6 | −1,8% | 3,9% |
| Aggiunta della V1 senza il debito | +2,40 | +1,86 |
| Aggiunta della V6 senza il debito | −0,19 | +0,49 |
| V1 con taglio a 2 ogni sera | 16,10%, aggiunta +1,50 | 9,87%, +0,95 |

* **Marzo 2020** (1/1-30/4), discesa: V1 −32,7%, V3 −31,4%, SPY −33,7%. **2022**: V1 −22,8%, V3 −25,1%, V4 −22,9%, SPY −24,5%.
* **Ordini alle 15:40** (barre da 5 minuti di Alpaca, rapporto sulla chiusura): V1 16,04%, discesa −32,7%, aggiunta +1,45, criterio sì;
  V2 16,12%; V5 15,25%; V6 13,13% (perde). Nessun ordine senza prezzo. V3 e V4 non misurate: TYD scambia troppo poco.
  È una misura che le regole condizionavano a minuti «già scaricati»: per i titoli non c'erano, li ho scaricati (trappola 45).
* **TYD a 0,10% per lato**: V3 15,24% (aggiunta +0,64), V4 15,82% (+1,25); criterio sì nel 2016-2024; nel 2003-2015 V3 no, V4 sì.

## Lettura fissata
| Condizione | Esito |
|---|---|
| V1 passa il criterio del proprietario nel 2016-2024 | sì (16,12% contro 14,41%; −32,7% contro −33,7%) |
| Parte aggiunta della V1 positiva nel 2003-2015 | sì (+0,96 somma dei giorni; +1,09 composto) |
| V6 non guadagna | sì (−1,12 l'anno; −0,19 anche senza il debito) |

Per le regole: **interessante**. Il passo previsto è della sessione principale (revisore, poi paper a tavolino); per il demo decide il
proprietario. Non è un giudizio di validità.

## Anomalie e possibili errori nei dati
* TYD: volume mediano 500-1.100 quote al giorno nel 2012-2018; 12 giorni d'ordine senza scambi nel 2016-2024 e 12 nel 2009-2015. V3 e V4
  lì sono ottimiste.
* SPY: Alpaca manca il dividendo di marzo 2016 (0,58 punti) e a marzo 2020 le chiusure differiscono fino a 2,7 punti (trappole 43 e 48).
  La prova usa Yahoo.
* FRED non rispondeva alla richiesta del programma: il DTB3 1996-2024 viene dal file già scaricato dalla prova 135 (identico a `contanti.py`
  sul 2016-2024).
* Correzioni dopo aver visto i numeri delle varianti: **nessuna**. Due verifiche sbagliate (tolleranza e tassa SEC lasciata accesa in un caso
  a costi zero) sono state corrette prima del primo calcolo delle varianti; il conto non è cambiato.

## Varianti non previste che proporrei (non eseguite)
* V1 con IEF al 90% (margine per l'ordine sul demo): solo come regola di esecuzione, da scrivere prima.

## Domande aperte
* Sul demo, IEF 100% sopra SPY 100% è il limite esatto del margine di notte: con che misura va l'ordine, e chi la fissa?
* Il 2025-2026 di questa prova si apre? Le regole: lo decide la sessione principale.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (18 punti, prima del calcolo). Le principali: «parte aggiunta» = conto meno SPY, somma dei giorni; «V6 non
guadagna» = aggiunta netta non positiva; discesa «non peggiore» senza tolleranza; leva 2 solo all'ingresso; interessi sui giorni di calendario.
