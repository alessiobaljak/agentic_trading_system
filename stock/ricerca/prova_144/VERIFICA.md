# Prova 144: controllo dei dati (22 dicembre 2026)

## Passo 1, copertura
`copertura.py` rilanciato: `copertura_eventi.csv` e `dati/senza_barre.txt` identici byte per byte. 1.365 eventi su 2.260 = 60,4% (per anno 51%-67%),
accordo fails/documento 99,6% su 667, fails/nomi 98,8% su 781.

## Passo 2, 50 eventi a caso a mano (seme 144) — `controllo_mano.py`, `risultati/controllo_mano_campione.csv`
48 simboli col nome del tempo; 2 (ZNB, SUNE) col simbolo di oggi della stessa società. Soglia 48: passa in tutte e due le letture. Controllo fatto
dalla stessa sessione che esegue la prova.

## Passo 3, prezzi (prima dei rendimenti) — `prezzi.py`, `controllo_dati.py`
1.322 simboli; 351 serie scaricate (grezze o rettificate), 0 errori. Sui 1.365 eventi coperti restano 1.294 validi (scartati: 32 storia sotto 60
giorni, 12 barre dopo il ritiro, 11 senza prezzo in D, 9 frazionamento o dividendo, 4 vuoto, 2 senza prezzi, 1 primo giorno senza volume);
676 col prezzo inchiodato. Nessuna serie si scosta oltre il 5% dalla 134 nel giorno D.

## Errore trovato DOPO il calcolo nell'elenco degli eventi (non corretto)
Il simbolo preso solo dal prefisso del documento (101 eventi su 1.365) a volte è di un'altra società: **CWI** (Carey Watermark, società non
quotata, letta come il fondo SPDR MSCI ACWI ex-US), **CPA** (Corporate Property Associates, non quotata, letta come Copa Holdings), **LPI** (Life
Partners, letta come Laredo Petroleum, +435% in un accordo). Nella versione fissata ne entra uno (CWI, +6,9% su circa il 3% del conto); nel
controllo senza filtro (V6) ne entrano almeno cinque, LPI compreso. L'elenco è stato usato così com'è, come dicono le regole.
Trovati con `controllo_solo_documento.py` (`risultati/solo_documento_nomi.csv`): la colonna «NO» contiene anche società rinominate, che sono giuste;
i tre casi sopra sono stati giudicati a mano dai nomi. Altri errori dello stesso tipo senza «fails» non si possono escludere.

## Verifiche sui conti — `verifiche_prova144.py`
13 passate, 0 fallite: contanti, peso e divisione, nessun ordine prima di D+6, incasso senza costo, guadagno di un accordo, debito al 6,75%, resto
in SPY, limite di 2 volte, un accordo per simbolo, periodo chiuso, operazioni coerenti con le regole, V1 ripetibile, controllo C1 rifatto a parte.

## Non fatto
Nessuna sensibilità all'ora d'ingresso o al ritardo di un giorno (non è fra le varianti). Il commit delle regole non è controllato con la storia di
git (bloccata per l'area): i file sono tracciati e senza modifiche.
