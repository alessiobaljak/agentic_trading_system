# Prova 140: verifica (22 dicembre 2026)
Fatta da chi ha calcolato la prova: non è la revisione. Regole: `REGOLE.md` (la storia di git su stock/ è chiusa: non ho controllato che siano
committate; il brief dice di sì). Letture: `AMBIGUITA.md`, scritte prima di V1, D1, D2.

## `verifiche_prova140.py`: 21 su 21 (`risultati/verifiche.txt`)
* Riferimento uguale alle serie registrate della 13 nei due periodi.
* Senza titoli aggiunti l'universo è identico a quello di `dati_comuni.universo_mensile(500)`.
* 500 titoli distinti ogni mese; aggiungere non fa entrare titoli vecchi nuovi.
* V1 rifatta con una seconda scrittura della notte (pandas, senza il codice della 13): scarto 1e-16.
* Nessuno sguardo avanti: universo e serie fino al 30/6/2020 uguali con i dati tagliati. La pulizia degli aggiunti usa invece la serie intera
  (doppioni, rettifica riscalata all'indietro), come nella 134.
* 12 + 12 notti di titoli aggiunti riscaricate da Alpaca: uguali.
* Una verifica è fallita alla prima corsa (barre a volume zero): contava il volume rettificato, arrotondato a zero sulle penny stock, e due
  barre con prezzo medio zero di titoli mai scelti (GLOW, SPCK). L'ho riscritta sul volume non rettificato delle colonne nell'universo.

## Altri controlli
* Dati: la quota di posti presa da simboli fuori dall'elenco comune (13,4% nel 2016 ... 3,5% nel 2024) è vicina alla misura delle regole.
* Doppioni: trovati e chiusi prima dei rendimenti CENN (rettifica diversa) e SQ/XYZ (cambio di nome). Restano 6 mesi con CZR vecchia e CZR
  aggiunta insieme (due società diverse: Eldorado e la vecchia Caesars) e coppie in fusione che si muovono insieme (due titoli veri).
* Periodo chiuso: già aperto per la 13; `segna_apertura` non chiamato; serie controllate con `controlla_serie(..., prova=13)`.

## Per rifare
`riferimento sviluppo|chiuso`, `scarica` (circa un'ora, dati in `dati_chiuso/`, 185 MB), `prova sviluppo`, poi `prova chiuso`,
`verifiche_prova140`. Tutti con `PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.<nome>`. Servono i dati della 13 e della 134.
`varianti.csv` è in sola aggiunta: rifare le corse aggiunge righe.
