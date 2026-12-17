# Libreria del proprietario, parte fattori e apprendimento (202 righe): cosa si trasporta alle monete

Scout del 17 dicembre 2026. Conteggio fatto a mano sulle 202 righe del file `libreria_fattori.csv`: **circa 73 trasportabili** (il dato esiste per le monete: prezzo, volume, funding, interesse aperto, ore), **circa 47 già provate**, **circa 26 non provate**; le altre 129 usano
bilanci, utili, previsioni degli analisti, brevetti, opzioni sulle azioni, proprietà istituzionale (non esistono per le monete) o sono studi di sintesi. Numeri delle prove dal registro (`python3 -m research.src.registro --cerca ...`). Nessun rendimento nuovo calcolato.
Il «già provata» vale per il verso e l'idea; la nostra sezione di sviluppo è 2021-2024.

## Trasportabili GIÀ PROVATE (esito: quasi tutte no)
| ID | Titolo breve | Provata | Dato crypto | Esito / atteso |
|---|---|---|---|---|
| 0410, 0411, 0258, 0263 | Momento 6-12 mesi, Trend Factor | sì: 3 CTREND, 10, 49 (X1), 207 (MF), M1-M8 | prezzo | no o solo con modelli (M7); nulla di nuovo |
| 0416 | Inversione a breve | sì: 24, 67 (G9), 85, 192 | prezzo, volume | no (192: −10% e −25%) |
| 0287 | Massimo del mese (MAX) | sì: 66 | prezzo | no |
| 0288 | Momento residuo | sì: 190 | prezzo | no |
| 0339, 0351, 0381, 0254 | Volatilità propria e totale | sì: 196 | prezzo | no (+9-11% lordo, anni negativi) |
| 0264, 0265, 0334, 0270 | Asimmetria, co-asimmetria, rischio di coda | sì: 150, 189 | prezzo, minuti | no |
| 0242 | Contro il beta | sì: 52 | prezzo | no |
| 0384 | Illiquidità di Amihud (e Corwin-Schultz) | sì: 194 | prezzo, volume | no (è la dimensione, rango −0,95) |
| 0421, 0425, 0399, 0400 | Dimensione, prezzo, volume scambiato | sì: 49 (X2), 222 (PN), 154, 20, 101 | prezzo, volume | no |
| 0396 | Momento dei settori | sì: 143 (SM), 142 (G1S) | prezzo, settori | no |
| 0366, 0324 | Ritardo di prezzo, settore grande guida i piccoli | sì: 195 (RD) | prezzo | no |
| 0225 | Notte contro giorno, fasce orarie; 0311, 0312, 0315, 0318 stagionalità oraria | sì: 202 (OS), 191 | ore | no |
| 0229, 0241, 0243 | Eventi macro, Fed | sì: 96 (G22), 98 (G23), 22 | prezzo | no |
| 0249, 0253, 0260 | Coppie, cointegrazione | sì: 40 | prezzo | no (+0,58% a operazione, p 0,21) |
| 0251, 0252, 0543 | Sentimento, testo | sì: 145 (NV), 125 (FG), 181 (TX) | notizie, indice | no |
| 0237, 0240 | Crolli del momento, momento corretto | in parte: 207, 204, R1, F6 | prezzo | no |
| 0533, 0537, 0542, 0544 | Apprendimento: Kelly, Gu; libro degli ordini | sì: M7 (23-29), 213 (MI), 215 (LO), 153 | tutti | M7 sì (paper), il resto no |
| 0415, 0320, 0353, 0333 | Quotazioni nuove, emissione di titoli | sì: N1-N3 (18, 30), 131 (DI) | prezzo, dati nuovi | N3 passa (evento) |
| 0232, 0235 | Costi di transazione, giro basso | sì: 238 (F5 lenta), costi nelle regole | prezzo | ritocco costi |

## Trasportabili NON PROVATE (con il dato crypto e l'atteso: probabilità x ritorno, in USDT l'anno su 1.000)
| ID | Titolo breve | Dato crypto | Atteso |
|---|---|---|---|
| 0392, 0393 | **Variabilità del volume e del giro d'affari** (Chordia 2001) | `quote_volume` giornaliero | circa 6: **scelta 1 (VV)** |
| 0313, 0314, 0316, 0317, 0319 (e 0311-0318) | **Stagionalità a ritardi periodici per moneta** (Heston-Sadka 2008) | rendimenti settimanali | circa 3: **scelta 2 (SW)** |
| 0250 | **Inversione del residuo dal mercato** (Avellaneda-Lee 2010) | prezzi giornalieri | circa 6: **scelta 3 (RR)** |
| 0280 | Momento intermedio (mesi 7-12) | prezzo | circa 2 (famiglia momento già provata) |
| 0325, 0347, 0394 | Momento delle junk, momento + inversione, momento con volume alto (Lee-Swaminathan 2000) | prezzo, volume | circa 2 (parenti di 49, 192) |
| 0335, 0336, 0337 | Giorni senza scambi (Liu 2006) | minuti senza volume (candele a 1 minuto, non tutte scaricate) | circa 1 (24 ore su 24: pochi zeri) |
| 0338 | Momento per età | giorno dalla prima candela | circa 1 (N1-N3 coprono l'età) |
| 0383 | Beta della liquidità (Pastor-Stambaugh) | volume, prezzo | circa 1 |
| 0418 | Inversione a 3-5 anni | storia solo dal 2019-2020 | 0 (dato insufficiente) |
| 0227, 0534 | IPCA, immagini del prezzo (Jiang-Kelly-Xiu 2023) | prezzi | circa 2 (prove 213, 215, M7 già prese la parte utile) |
| 0385, 0364 | Ampiezza della proprietà; vincoli di vendita | non esiste (conti per moneta: solo i grandi/piccoli di 11) | 0 |

## Non trasportabili (129 righe)
Bilanci, utili, previsioni, brevetti, spese pubblicitarie, debito, dividendi, opzioni sulle azioni, proprietà istituzionale, qualità, valore (e i riassunti: 0219-0224, 0231, 0236, 0239, 0245, 0227, 0228, 0230, 0238, 0244, 0246, 0256, 0257, 0259).

## Le tre scelte (con un perché forte, mai provate)
1. **VV** (`regole_volatilita_volume_2026-12-17.md`): la variabilità del volume. Chordia-Subrahmanyam-Anshuman, JFE 2001; chi compra nei picchi di attenzione paga. Atteso circa 6.
2. **RR** (`regole_inversione_residuo_2026-12-17.md`): l'inversione del residuo dal mercato. Avellaneda-Lee, Quantitative Finance 2010; l'inversione grezza mescola il rimbalzo di tutto il mercato. Atteso circa 6.
3. **SW** (`regole_stagionalita_per_moneta_2026-12-17.md`): la stagionalità a ritardi di 4 settimane per moneta. Heston-Sadka, JFE 2008. Atteso circa 3.

Onestà: le prove vicine (196, 194, 192, 202, 189) sono tutte «no»; il pozzo dei fattori delle azioni è quasi vuoto, atteso totale circa 15 USDT l'anno. Nessuna è una strategia da punti percentuali al giorno come F5.
