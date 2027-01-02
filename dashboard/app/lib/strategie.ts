'use client';

/**
 * Le strategie in corso lette dalla dashboard (10 nov 2026, il proprietario: «una Dashboard pulita semplice e veloce da leggere
 * che mi permetta in tempo reale di vedere come stanno andando le diverse strategie paper demo etc»).
 *
 * Chi scrive (la forma dei dati è la loro):
 *   - bot/portafoglio/f5.py      → /paper_g1, /paper_g1n, /paper_g11, /paper_f5, /paper_g1t, /paper_g1tm, /paper_f5t, /paper_f5tc, /paper_f5tb: `stato`, `giorni/{AAAA-MM-GG}` (il valore
 *                                  dell'ultima ora del giorno UTC), `ribilanciamenti/{AAAA-MM-GG}`;
 *   - bot/portafoglio/eventi.py  → /paper_eventi: `stato`, `giorni` (scritti dal 3 novembre: il primo giorno registrato non è il
 *                                  primo giorno della strategia);
 *   - bot/portafoglio/demo_binance.py → /demo_binance: `stato`, `giorni` della fase in corso (a 1.000 USDT dall'8 novembre),
 *                                  `fasi/{nome}/giorni` le fasi di prima, `ribilanciamenti`, `allarme`, `allarmi/{tipo}`, `fermo`,
 *                                  `confronto`, `errore`;
 *   - bot/portafoglio/demo_binance_2.py → /demo_binance_2: la stessa forma, il secondo conto demo con F5 con la tendenza e il tetto
 *                                  al 50% (dal 21 dicembre 2026, 1.000 USDT; la decisione è quella di /paper_f5tb);
 *   - bot/portafoglio/paper_come_demo.py → /paper_mercato/{nome}: la stessa forma dei demo, prezzi veri; il seguito di ogni paper dal 28 dicembre
 *                                  del paper con lo stesso codice dei demo e una borsa finta (dal 28 dicembre 2026; il proprietario: «i
 *                                  conti paper siano esattamente replicanti quelli del demo»); la decisione è quella di /paper_{nome};
 *   - bot/portafoglio/conto_vero.py → /conto_vero: `stato` (spento: «spento: <motivo>», `acceso: false`), `allarmi`, `fermo`,
 *                                  `versione` (il commit in esecuzione, quello approvato letto, se coincidono);
 *   - bot/main.py                → /bot_status/heartbeat (secondi), a ogni giro del ciclo.
 *   - il proprietario, da qui    → /commands/conto_vero_versione_approvata, /commands/conto_vero_riparti e
 *                                  /commands/conto_vero_riparti_conferma (12 nov 2026): si rileggono per mostrare a che punto sono.
 *
 * Qui solo lettura: i comandi del demo («chiudi tutto», «riparti») stanno in components/strategie/ComandiDemo.tsx, quelli del conto
 * vero (approva la versione, chiudi tutto, riparti in due passi) in components/strategie/ComandiContoVero.tsx.
 */
import { useEffect, useMemo, useState } from 'react';
import { limitToLast, onValue, orderByKey, query, ref } from 'firebase/database';
import { giornoUtc, metricheDaSerie, rendimentiGiornalieri, type Giorni, type Metriche } from './conti';
import { getRtdb } from './firebase';

// i conti e i formati comuni (anche alle azioni) stanno in lib/conti.ts; qui si riesportano per le schede crypto
export * from './conti';

export type Tipo = 'paper' | 'demo' | 'vero';

export interface DefStrategia {
  /** il ramo su Firebase, anche chiave stabile della strategia (il colore la segue, non l'ordine) */
  ramo: string;
  nome: string;
  /** il nome corto dei pulsanti (scheda Dettagli) */
  breve: string;
  /** il nome nell'indirizzo della pagina Dettagli (#crypto/dettagli/<pagina>) */
  pagina: string;
  descrizione: string;
  /** con quanti soldi lavora come nella ricerca (audits/reports/2027-01-02-CAPITALE.md; il proprietario, 2 gennaio 2027: «se ci sono strategie che richiedono più di 1000 per funzionare dovremmo saperlo») */
  capitale?: string;
  tipo: Tipo;
  /** il campo dello stato con il capitale di partenza */
  base: 'capitale' | 'capitale_iniziale';
  /** il colore della serie (token CSS, validato con lo strumento della skill dataviz: chiaro su #ffffff, scuro su #1a1a19) */
  colore: string;
  /** un conto paper come il demo: forma e regole del demo, ma nessun ordine vero (niente pulsanti, etichetta «ordini simulati») */
  finto?: boolean;
  /** gli ordini d'acquisto in attesa sotto il prezzo (bot/portafoglio/paper_rete.py): niente ribilanciamenti né pesi, solo acquisti nei crolli */
  rete?: boolean;
  /** la vendita delle monete di tendenza (bot/portafoglio/paper_tendenza.py): lavora a casi (una venduta, dieci comprate, tre giorni), niente ribilanciamenti né pesi, e nessun passato prima del 1° gennaio 2027 */
  casi?: boolean;
  /** l'ordine lontano che segue il Bitcoin (bot/portafoglio/paper_crolli.py, prova 348): acquisti singoli di al massimo 24 ore, niente ribilanciamenti né pesi */
  crolli?: boolean;
  /** tolta dal paper: non si vede più da nessuna parte (il proprietario, 30 dicembre 2026); definizione, storico e dati su Firebase restano salvati */
  tolta?: { il: string; perche: string };
  /** nata dopo la chiusura del 2025-2026: niente «mese per mese» dal 2021 (il periodo chiuso non si apre) */
  senzaPassato?: boolean;
  /** il conto con cui il paper prosegue dal 28 dicembre 2026, e quanto valeva il paper in quel momento (`unisciStato`, `unisciGiorni`) */
  dal28?: { ramo: string; valore: number };
  /** solo i demo: il paper di cui il demo esegue la decisione (i pesi «voluti» della pagina Dettagli) */
  segue?: string;
  /** vero se il primo giorno registrato parte dal capitale di partenza (il demo, fase in corso: `parti_da_zero`; i paper nati dal 20
   *  dicembre 2026 con la tendenza, partiti da 10.000 il primo giorno: senza, il loro primo giorno non si vedeva) */
  primoGiornoDallaBase: boolean;
  unita: '$' | 'USDT';
  /** solo le azioni: i giorni sono quelli di borsa (niente sabato, domenica e feste) */
  borsa?: boolean;
}

/** L'ordine dei colori è quello della tavolozza validata (slot 1-6), assegnato alla strategia una volta per tutte. */
const DI_PARTENZA: DefStrategia[] = [
  {
    ramo: 'demo_binance', pagina: 'g1demo', breve: 'G1 demo', nome: 'G1 sul conto demo', tipo: 'demo', base: 'capitale_iniziale', colore: 'var(--serie-2)',
    primoGiornoDallaBase: true, unita: 'USDT', segue: 'paper_g1',
    descrizione: 'Prova se gli ordini di G1 partono bene sul conto demo di Binance. Non dice quanto si guadagna: sul demo mancano alcune monete e i prezzi sono suoi. Il guadagno si guarda in G1, nel paper.',
  },
  {
    ramo: 'demo_binance_2', pagina: 'f5demo', breve: 'F5 tetto 50% demo', nome: 'F5 con la tendenza e il tetto al 50% sul secondo conto demo',
    tipo: 'demo', base: 'capitale_iniziale', colore: 'var(--serie-11)', primoGiornoDallaBase: true, unita: 'USDT', segue: 'paper_f5tb',
    descrizione: 'Prova se gli ordini partono bene sul secondo conto demo di Binance, con 1.000 USDT finti, dal 21 dicembre 2026. Non dice quanto si guadagna: sul demo mancano alcune monete e i prezzi sono suoi. Il guadagno si guarda in F5 tetto 50%, nel paper.',
  },
  {
    ramo: 'conto_vero', pagina: 'contovero', breve: 'Conto vero', nome: 'Conto vero', tipo: 'vero', base: 'capitale_iniziale', colore: 'var(--serie-7)',
    primoGiornoDallaBase: true, unita: 'USDT',
    descrizione: 'La strategia scelta da te con soldi veri sul conto di Binance, con tutto il saldo dei future letto da Binance, senza tetto. Quale strategia è, lo dice il bot nella scheda del conto vero, riga «Strategia».',
  },
  {
    ramo: 'paper_g1', pagina: 'g1', breve: 'G1', nome: 'G1', tipo: 'paper', base: 'capitale', colore: 'var(--serie-1)', primoGiornoDallaBase: false,
    unita: '$',
    capitale: 'Capitale minimo: 500 USDT, meglio 1.000.',
    descrizione: 'Il funding fra monete: compra quelle che pagano meno funding e vende quelle che pagano di più. Decide ogni giorno.',
  },
  {
    ramo: 'paper_g1t', pagina: 'g1tendenza', breve: 'G1 tendenza', nome: 'G1 con la tendenza', tipo: 'paper', base: 'capitale', colore: 'var(--serie-8)',
    primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT, meglio 1.000.',
    descrizione: 'Come G1, ma compra una moneta solo se sta sopra la sua media dei 20 giorni e la vende solo se sta sotto (dal 20 dicembre 2026).',
  },
  {
    ramo: 'paper_g1tm', pagina: 'g1tendenzameta', breve: 'G1 tendenza ½', nome: 'G1 con la tendenza a metà', tipo: 'paper', base: 'capitale',
    colore: 'var(--serie-9)', primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT, meglio 1.000.',
    descrizione: 'Come G1, ma le monete contro la loro media dei 20 giorni tengono metà del peso (dal 20 dicembre 2026).',
  },
  {
    ramo: 'paper_g1n', pagina: 'g1neutra', breve: 'G1 neutra', nome: 'G1 neutra', tipo: 'paper', base: 'capitale', colore: 'var(--serie-4)', primoGiornoDallaBase: false,
    unita: '$',
    capitale: 'Capitale minimo: 500 USDT, meglio 1.000.',
    descrizione: 'Come G1, con i due lati pesati perché i movimenti del mercato intero contino poco.',
  },
  {
    ramo: 'paper_g11', pagina: 'g11', breve: 'G11', nome: 'G11', tipo: 'paper', base: 'capitale', colore: 'var(--serie-3)', primoGiornoDallaBase: false,
    unita: '$',
    capitale: 'Capitale minimo: 500 USDT, meglio 1.000.',
    descrizione: 'Come G1, guardando anche il funding dell\'ultimo giorno.',
  },
  {
    ramo: 'paper_f5', pagina: 'f5', breve: 'F5', nome: 'F5', tipo: 'paper', base: 'capitale', colore: 'var(--serie-5)', primoGiornoDallaBase: false,
    unita: '$',
    capitale: 'Capitale minimo: 500 USDT.',
    descrizione: 'Come G1, ma cambia le posizioni solo il lunedì.',
  },
  {
    ramo: 'paper_f5t', pagina: 'f5tendenza', breve: 'F5 tendenza', nome: 'F5 con la tendenza', tipo: 'paper', base: 'capitale', colore: 'var(--serie-10)',
    primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT.',
    descrizione: 'Come F5, ma il lunedì compra una moneta solo se sta sopra la sua media dei 20 giorni e la vende solo se sta sotto (dal 21 dicembre 2026).',
  },
  {
    ramo: 'paper_f5tc', pagina: 'f5tetto', breve: 'F5 tetto 30%', nome: 'F5 con la tendenza e il tetto al 30%', tipo: 'paper', base: 'capitale',
    colore: 'var(--serie-12)', primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT.',
    descrizione: 'Come F5 con la tendenza, ma il lunedì nessuna moneta pesa più del 30% del capitale: il resto va alle altre dello stesso lato (dal 21 dicembre 2026).',
  },
  {
    ramo: 'paper_f5tb', pagina: 'f5tendenzatetto50', breve: 'F5 tetto 50%', nome: 'F5 con la tendenza e il tetto al 50%', tipo: 'paper', base: 'capitale',
    colore: 'var(--serie-13)', primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT.',
    descrizione: 'Come F5 con la tendenza, con nessuna moneta sopra il 50% del conto il lunedì (dal 21 dicembre 2026).',
  },
  {
    ramo: 'paper_f5tl', pagina: 'f5tendenzacomprate', breve: 'F5 tendenza comprate', nome: 'F5 con la tendenza solo sulle comprate', tipo: 'paper',
    base: 'capitale', colore: 'var(--serie-15)', primoGiornoDallaBase: true, unita: '$',
    capitale: 'Capitale minimo: 500 USDT.',
    descrizione: 'Come F5 con la tendenza e il tetto al 50%, ma la tendenza sceglie solo le monete da comprare; le vendute sono quelle di F5.',
  },
  {
    ramo: 'paper_come_demo/oab', pagina: 'ordinisotto4', breve: 'Ordini sotto 4 ore', nome: 'Ordini sotto il prezzo, 4 ore', tipo: 'demo', finto: true, rete: true,
    tolta: { il: '2026-12-29', perche: 'sul 2025-2026 ha perso il 3,1%' },
    base: 'capitale_iniziale', colore: 'var(--serie-16)', primoGiornoDallaBase: true, unita: 'USDT',
    descrizione: 'Tiene ordini d\'acquisto molto sotto il prezzo su 100 monete: compra solo nei crolli improvvisi, da chi vende per forza, e rivende dopo 4 ore. Sta quasi sempre ferma.',
  },
  {
    ramo: 'paper_come_demo/oac', pagina: 'ordinisotto24', breve: 'Ordini sotto 24 ore', nome: 'Ordini sotto il prezzo, 24 ore', tipo: 'demo', finto: true, rete: true,
    tolta: { il: '2026-12-29', perche: 'nel crollo del 10 ottobre 2025 il conto finiva sotto zero' },
    base: 'capitale_iniziale', colore: 'var(--serie-17)', primoGiornoDallaBase: true, unita: 'USDT',
    descrizione: 'Come quella da 4 ore, ma con ordini un po\' meno lontani dal prezzo (compra più spesso) e rivende dopo 24 ore.',
  },
  {
    ramo: 'paper_mercato/tendenza', pagina: 'moneteditendenza', breve: 'Monete di tendenza', nome: 'Vendere le monete di tendenza', tipo: 'demo', finto: true, casi: true,
    base: 'capitale_iniziale', colore: 'var(--serie-16)', primoGiornoDallaBase: true, unita: 'USDT',
    capitale: 'Capitale minimo: 1.000 USDT con dieci monete scelte a sorte, 5.000 con tutte.',
    descrizione: 'Quando una moneta entra fra le più cercate di CoinGecko la vende per tre giorni e compra altre dieci monete per lo stesso valore. Se la venduta sale del 25% esce subito. Casi dal 1° gennaio 2027.',
  },
  {
    ramo: 'paper_mercato/crolli', pagina: 'crolli', breve: 'Comprare i crolli', nome: 'Comprare le monete che crollano da sole', tipo: 'demo', finto: true, crolli: true,
    base: 'capitale_iniziale', colore: 'var(--serie-14)', primoGiornoDallaBase: true, unita: 'USDT',
    capitale: 'Capitale minimo: 1.000 USDT, meglio 2.000.',
    descrizione: 'Su 50 monete tiene un ordine d\'acquisto il 12% sotto il prezzo giusto rispetto al Bitcoin: compra solo se una moneta crolla da sola, e la rivende al rimbalzo o dopo 24 ore. Sta quasi sempre ferma.',
  },
  {
    ramo: 'paper_eventi', pagina: 'eventi', breve: 'Eventi', nome: 'Eventi', tipo: 'paper', base: 'capitale', colore: 'var(--serie-6)', primoGiornoDallaBase: false,
    unita: '$',
    capitale: 'Capitale minimo: circa 2.000 USDT.',
    descrizione: 'Monete appena quotate e funding al tetto: vende la moneta e compra Bitcoin per lo stesso valore, per qualche giorno.',
  },
];

/**
 * Un conto solo per strategia (il proprietario, 29 dicembre 2026: «non puoi modificare i conti di sempre, quelli originali, e adattarli [...] lasciando
 * anche gli importi di partenza originali tipo 10k»). Ogni paper tiene il suo storico e i suoi importi; dalla mattina del 28 dicembre 2026 il valore
 * prosegue con il conto che ha le regole d'ordine del demo e i prezzi veri (bot/portafoglio/paper_come_demo.py, /paper_mercato/{nome}, 1.000 USDT):
 * stesso guadagno in percentuale, riportato all'importo che la strategia aveva quando è partito (docs/state.md del 28 dicembre, 08:21 UTC).
 * Le decisioni restano del paper. I due gemelli sui dati del demo (/paper_come_demo/g1 e f5tb) servono solo al controllo e non si mostrano.
 */
export const DAL_28 = '2026-12-28';
const CONTO_DAL_28 = 1_000;
const VALORE_AL_28: Record<string, number> = {
  f5: 11288.08, f5t: 9498.76, f5tc: 9510.05, f5tb: 9534.6, f5tl: 10000, g1: 10525.25, g1t: 9889.34, g1tm: 9570.54, g11: 10959.54, g1n: 10486.66,
};
export const STRATEGIE: DefStrategia[] = DI_PARTENZA.filter((s) => !s.tolta).map((s) => {
  const nome = s.ramo.replace('paper_', '');
  return s.tipo === 'paper' && VALORE_AL_28[nome] ? {
    ...s, dal28: { ramo: `paper_mercato/${nome}`, valore: VALORE_AL_28[nome] },
    descrizione: `${s.descrizione} Dal 28 dicembre 2026 compra e vende con le regole d'ordine del demo e i prezzi veri di Binance.`,
  } : s;
});

/** Lo stato del conto unico: importi e storico del paper, valore e posizioni del conto dal 28 dicembre. */
export function unisciStato<S extends StatoRamo>(def: DefStrategia, paper: S | null, dopo: StatoRamo | null | undefined): S | null {
  if (!def.dal28 || !paper || dopo?.equity == null) return paper;
  return {
    ...paper, stato: dopo.stato ?? paper.stato, equity: Number(dopo.equity) * (def.dal28.valore / CONTO_DAL_28), long: dopo.long, short: dopo.short, aggiornato: dopo.aggiornato,
  };
}

/** I valori di fine giorno del conto unico: quelli del paper fino al 27 dicembre, poi quelli del conto nuovo alla stessa scala. */
export function unisciGiorni(def: DefStrategia, paper: Giorni | null, dopo: Giorni | null | undefined): Giorni | null {
  if (!def.dal28 || !paper || !dopo) return paper;
  const k = def.dal28.valore / CONTO_DAL_28;
  return {
    ...Object.fromEntries(Object.entries(paper).filter(([g]) => g < DAL_28)),
    ...Object.fromEntries(Object.entries(dopo).filter(([g]) => g >= DAL_28).map(([g, v]) => [g, Number(v) * k])),
  };
}

/** F5 e le sue versioni cambiano le posizioni solo il lunedì; G1 e le sue ogni giorno. */
export const decideIlLunedi = (def: DefStrategia) => /(^|[_/])f5/.test(def.ramo) || def.ramo === 'demo_binance_2';

export const defDi = (ramo: string) => STRATEGIE.find((s) => s.ramo === ramo)!;

/* ------------------------------------------------------------------ forme dei dati */
export interface StatoRamo {
  stato?: string;
  acceso?: boolean;
  equity?: number;
  capitale?: number;
  capitale_iniziale?: number;
  rendimento?: number;
  long?: number;
  short?: number;
  ultimo_lunedi?: string;
  aggiornato?: number;
  // eventi
  aperte_n3?: number;
  aperte_e4?: number;
  chiuse?: number;
  rendimento_medio?: number | null;
  // demo
  saldo?: number;
  massimo?: number;
  dal_massimo?: number;
  stop_a?: number;
  limite_eseguiti?: number;
  limite_totali?: number;
  ordini_in_attesa?: number;
  conto_ridotto?: number | null;
  /** il capitale con cui il demo lavorerà dalla prossima decisione (il file ops/<ramo>_capitale), finché non parte */
  capitale_in_attesa?: number | null;
}

/** Il demo acceso che non ha ancora comprato con il suo capitale (il secondo demo prima del primo acquisto, 20 dicembre 2026): i numeri
 *  dello stato sono quelli del conto intero (5.000 USDT finti), non del conto con cui lavorerà; si mostra il capitale in attesa. */
export function capitaleNonAncoraPartito(def: DefStrategia, s: StatoRamo | null | undefined): number | null {
  if (def.tipo !== 'demo' || !s || s.conto_ridotto != null) return null;
  const c = Number(s.capitale_in_attesa ?? 0);
  return c > 0 ? c : null;
}

/** Il testo della partenza di un demo non ancora partito (la decisione del primo acquisto: F5 il lunedì, G1 ogni notte). */
export function testoInAttesa(def: DefStrategia, capitale: number): string {
  const quando = decideIlLunedi(def) ? 'lunedì alle 01:05 (ora svizzera), alla decisione di F5' : 'alle 01:05 (ora svizzera)';
  return `Lavora come un conto da ${soldiInterni(capitale)} USDT: compra la prima volta ${quando}. Fino ad allora niente posizioni.`;
}
const soldiInterni = (x: number) => x.toLocaleString('it-IT', { maximumFractionDigits: 0 });

export interface Ribilancio {
  chiave: string;
  entrate?: number;
  uscite?: number;
  /** paper: l'ora del ribilancio (s) */
  eseguito?: number;
  /** demo: l'ora degli ordini (s) */
  piazzati?: number;
  ordini?: number;
  rifiutati?: unknown[];
  solo_eventi?: boolean;
}

export interface Allarme {
  ora?: number;
  testo?: string;
  posizioni?: string[];
  monete?: string[];
}
export interface Fermo {
  motivo?: string;
  ora?: number;
  chiuse?: number;
  vuoto?: number;
  pulsante?: number;                   // il conto vero: pulsante premuto da fermo, niente ripartenza da sola (12 dicembre 2026)
  ripartenza_da_sola_rifiutata?: number;
}
export interface Confronto {
  ora?: number;
  differenze?: { simbolo: string; scarto: number }[];
  scarto_totale?: number;
  monete?: number;
}
export interface Errore {
  testo?: string;
  ora?: number;
  dove?: string;
}

export interface DatiRamo {
  stato: StatoRamo | null;
  giorni: Giorni | null;
  ultimoRibilancio: Ribilancio | null;
  /** vero quando lo stato è arrivato (anche vuoto): per distinguere «sto leggendo» da «spento» */
  arrivato: boolean;
}

export interface DatiDemo {
  fasi: Record<string, { giorni?: Giorni | null } | null> | null;
  allarme: Allarme | null;
  allarmi: Record<string, Allarme | null> | null;
  fermo: Fermo | null;
  confronto: Confronto | null;
  errore: Errore | null;
}

/** /conto_vero/versione, scritta dal bot (bot/portafoglio/conto_vero.py, `_pubblica_versione`), anche da spento. */
export interface VersioneContoVero {
  /** il commit che il bot sta eseguendo (HEAD del repository all'avvio del processo), 40 caratteri */
  commit?: string;
  /** la data del commit, ISO */
  data?: string;
  titolo?: string;
  /** la strategia che questo codice esegue sul conto vero (`STRATEGIA`): va mostrata prima di approvare (problema C441) */
  strategia?: string;
  /** vero se i file caricati dal bot sono uguali a quel commit; altrimenti `motivo` dice perché */
  pulito?: boolean;
  motivo?: string;
  /** il commit approvato che il bot ha letto all'ultimo controllo (ogni minuto) */
  approvata?: string;
  /** vero se per il bot il codice in esecuzione è quello approvato; altrimenti `blocco` dice perché */
  coincidono?: boolean;
  blocco?: string;
  aggiornato?: number;
}

/** /commands/conto_vero_versione_approvata: fra gli utenti la scrive solo il proprietario, da «Approva questa versione» (la chiave
 *  di amministratore di Firebase ignora le regole: nessun codice del repository la scrive, lo controlla un test). */
export interface VersioneApprovata {
  commit?: string;
  /** millisecondi (l'ora del server di Firebase) */
  ora?: number;
}

export interface DatiContoVero {
  allarmi: Record<string, Allarme | null> | null;
  fermo: Fermo | null;
  versione: VersioneContoVero | null;
  /** vero quando /conto_vero/versione è arrivata (anche vuota) */
  versioneArrivata: boolean;
  approvata: VersioneApprovata | null;
  /** i due passi del «riparti» come sono adesso su Firebase: la richiesta (vero) e la conferma (l'ora del fermo, in testo) */
  riparti: boolean | null;
  ripartiConferma: string | null;
}

export const CONTO_VERO_VUOTO: DatiContoVero = {
  allarmi: null, fermo: null, versione: null, versioneArrivata: false, approvata: null, riparti: null, ripartiConferma: null,
};

export interface DatiStrategie {
  rami: Record<string, DatiRamo>;
  /** il primo demo (G1), come prima */
  demo: DatiDemo;
  /** ogni demo per il suo ramo (demo_binance, demo_binance_2) */
  demi: Record<string, DatiDemo>;
  contoVero: DatiContoVero;
  /** l'ultimo battito del ciclo del bot, in secondi */
  battito: number | null;
  battitoArrivato: boolean;
}

const VUOTO_RAMO: DatiRamo = { stato: null, giorni: null, ultimoRibilancio: null, arrivato: false };
export const DEMO_VUOTO: DatiDemo = { fasi: null, allarme: null, allarmi: null, fermo: null, confronto: null, errore: null };
/** i rami dei conti demo, nell'ordine delle schede */
export const RAMI_DEMO = STRATEGIE.filter((s) => s.tipo === 'demo').map((s) => s.ramo);

/** Legge in diretta tutto ciò che serve alla prima schermata (solo i rami che servono, non /bot_status intero). */
export function useStrategie(): DatiStrategie {
  const [rami, setRami] = useState<Record<string, DatiRamo>>({});
  const [demi, setDemi] = useState<Record<string, DatiDemo>>({});
  const [contoVero, setContoVero] = useState<DatiContoVero>(CONTO_VERO_VUOTO);
  const [battito, setBattito] = useState<number | null>(null);
  const [battitoArrivato, setBattitoArrivato] = useState(false);

  useEffect(() => {
    const db = getRtdb();
    const metti = (ramo: string, campo: keyof DatiRamo, valore: unknown) =>
      setRami((p) => ({ ...p, [ramo]: { ...(p[ramo] ?? VUOTO_RAMO), [campo]: valore, ...(campo === 'stato' ? { arrivato: true } : {}) } }));
    const stop: (() => void)[] = [];
    for (const s of STRATEGIE) {
      stop.push(onValue(ref(db, `${s.ramo}/stato`), (x) => metti(s.ramo, 'stato', x.val())));
      if (s.tipo === 'vero') continue; // spento: niente giorni da leggere finché non parte
      stop.push(onValue(ref(db, `${s.ramo}/giorni`), (x) => metti(s.ramo, 'giorni', x.val())));
      stop.push(onValue(query(ref(db, `${s.ramo}/ribilanciamenti`), orderByKey(), limitToLast(1)), (x) => {
        const v = (x.val() ?? {}) as Record<string, Omit<Ribilancio, 'chiave'>>;
        const chiave = Object.keys(v).sort().pop();
        metti(s.ramo, 'ultimoRibilancio', chiave ? { chiave, ...v[chiave] } : null);
      }));
      if (s.dal28) {
        const dopo = s.dal28.ramo;
        stop.push(onValue(ref(db, `${dopo}/stato`), (x) => metti(dopo, 'stato', x.val())));
        stop.push(onValue(ref(db, `${dopo}/giorni`), (x) => metti(dopo, 'giorni', x.val())));
      }
    }
    for (const ramo of RAMI_DEMO) {
      const d = (campo: keyof DatiDemo) => (x: { val: () => unknown }) =>
        setDemi((p) => ({ ...p, [ramo]: { ...(p[ramo] ?? DEMO_VUOTO), [campo]: x.val() as never } }));
      for (const campo of ['fasi', 'allarme', 'allarmi', 'fermo', 'confronto', 'errore'] as const) {
        stop.push(onValue(ref(db, `${ramo}/${campo}`), d(campo)));
      }
    }
    const v = (campo: keyof DatiContoVero) => (x: { val: () => unknown }) =>
      setContoVero((p) => ({ ...p, [campo]: x.val() as never }));
    stop.push(onValue(ref(db, 'conto_vero/allarmi'), v('allarmi')));
    stop.push(onValue(ref(db, 'conto_vero/fermo'), v('fermo')));
    stop.push(onValue(ref(db, 'conto_vero/versione'), (x) =>
      setContoVero((p) => ({ ...p, versione: x.val() as VersioneContoVero | null, versioneArrivata: true }))));
    stop.push(onValue(ref(db, 'commands/conto_vero_versione_approvata'), v('approvata')));
    stop.push(onValue(ref(db, 'commands/conto_vero_riparti'), (x) =>
      setContoVero((p) => ({ ...p, riparti: x.val() === true }))));
    stop.push(onValue(ref(db, 'commands/conto_vero_riparti_conferma'), (x) =>
      setContoVero((p) => ({ ...p, ripartiConferma: typeof x.val() === 'string' ? (x.val() as string) : null }))));
    stop.push(onValue(ref(db, 'bot_status/heartbeat'), (x) => {
      const n = Number(x.val());
      setBattito(Number.isFinite(n) && n > 0 ? (n > 1e12 ? n / 1000 : n) : null);
      setBattitoArrivato(true);
    }));
    return () => stop.forEach((f) => f());
  }, []);

  const uniti = useMemo(() => {
    const out = { ...rami };
    for (const s of STRATEGIE) {
      const paper = rami[s.ramo];
      const dopo = s.dal28 && rami[s.dal28.ramo];
      if (paper && dopo) out[s.ramo] = { ...paper, stato: unisciStato(s, paper.stato, dopo.stato), giorni: unisciGiorni(s, paper.giorni, dopo.giorni) };
    }
    return out;
  }, [rami]);
  return { rami: uniti, demo: demi.demo_binance ?? DEMO_VUOTO, demi, contoVero, battito, battitoArrivato };
}

/** Quello che serve alla riga di stato in cima a tutte le pagine Crypto: il battito, l'ultimo aggiornamento delle strategie, gli
 *  allarmi e il fermo del demo, gli allarmi del conto vero. Più leggero di `useStrategie` (niente giorni né ribilanciamenti). */
export interface StatoCrypto {
  battito: number | null;
  battitoArrivato: boolean;
  aggiornato: number | null;
  demo: Pick<DatiDemo, 'allarme' | 'allarmi' | 'fermo'>;
  /** il secondo conto demo (F5 con la tendenza e il tetto al 50%) */
  demo2: Pick<DatiDemo, 'allarme' | 'allarmi' | 'fermo'>;
  contoVero: Pick<DatiContoVero, 'allarmi' | 'fermo'>;
}

export function useStatoCrypto(): StatoCrypto {
  const [battito, setBattito] = useState<number | null>(null);
  const [battitoArrivato, setBattitoArrivato] = useState(false);
  const [aggiornati, setAggiornati] = useState<Record<string, number>>({});
  const [demo, setDemo] = useState<StatoCrypto['demo']>({ allarme: null, allarmi: null, fermo: null });
  const [demo2, setDemo2] = useState<StatoCrypto['demo2']>({ allarme: null, allarmi: null, fermo: null });
  const [contoVero, setContoVero] = useState<StatoCrypto['contoVero']>({ allarmi: null, fermo: null });
  useEffect(() => {
    const db = getRtdb();
    const stop = STRATEGIE.map((s) => onValue(ref(db, `${s.ramo}/stato/aggiornato`), (x) => {
      const n = Number(x.val());
      setAggiornati((p) => ({ ...p, [s.ramo]: Number.isFinite(n) ? n : 0 }));
    }));
    stop.push(onValue(ref(db, 'bot_status/heartbeat'), (x) => {
      const n = Number(x.val());
      setBattito(Number.isFinite(n) && n > 0 ? (n > 1e12 ? n / 1000 : n) : null);
      setBattitoArrivato(true);
    }));
    stop.push(onValue(ref(db, 'demo_binance/allarme'), (x) => setDemo((p) => ({ ...p, allarme: x.val() }))));
    stop.push(onValue(ref(db, 'demo_binance/allarmi'), (x) => setDemo((p) => ({ ...p, allarmi: x.val() }))));
    stop.push(onValue(ref(db, 'demo_binance/fermo'), (x) => setDemo((p) => ({ ...p, fermo: x.val() }))));
    stop.push(onValue(ref(db, 'demo_binance_2/allarme'), (x) => setDemo2((p) => ({ ...p, allarme: x.val() }))));
    stop.push(onValue(ref(db, 'demo_binance_2/allarmi'), (x) => setDemo2((p) => ({ ...p, allarmi: x.val() }))));
    stop.push(onValue(ref(db, 'demo_binance_2/fermo'), (x) => setDemo2((p) => ({ ...p, fermo: x.val() }))));
    stop.push(onValue(ref(db, 'conto_vero/allarmi'), (x) => setContoVero((p) => ({ ...p, allarmi: x.val() }))));
    stop.push(onValue(ref(db, 'conto_vero/fermo'), (x) => setContoVero((p) => ({ ...p, fermo: x.val() }))));
    return () => stop.forEach((f) => f());
  }, []);
  const valori = Object.values(aggiornati).filter((x) => x > 0);
  return { battito, battitoArrivato, aggiornato: valori.length ? Math.max(...valori) : null, demo, demo2, contoVero };
}

/* ------------------------------------------------------------------ i conti di una strategia */
/** I valori di fine giorno con, per il giorno in corso, il valore di adesso dallo stato. */
export function serieConOggi(d: DatiRamo): Giorni {
  const g: Giorni = {};
  for (const [k, v] of Object.entries(d.giorni ?? {})) if (Number.isFinite(Number(v))) g[k] = Number(v);
  if (d.stato?.equity != null && d.stato.aggiornato) g[giornoUtc(d.stato.aggiornato)] = Number(d.stato.equity);
  return g;
}

export function metriche(def: DefStrategia, d: DatiRamo, adesso: number): Metriche {
  const base = Number(d.stato?.[def.base] ?? 0);
  return metricheDaSerie({
    serie: serieConOggi(d),
    valore: d.stato?.equity != null ? Number(d.stato.equity) : null,
    base: base > 0 ? base : null,
    aggiornato: d.stato?.aggiornato ?? null,
    primoGiornoDallaBase: def.primoGiornoDallaBase,
    adesso,
  });
}

/* ------------------------------------------------------------------ G1 sul demo contro G1 nel paper, giorno per giorno */
export interface RigaConfronto {
  giorno: string;
  paper: number | null;
  demo: number | null;
  differenza: number | null;
  /** la fase del demo: null = quella in corso */
  fase: string | null;
  nota: string | null;
  inCorso: boolean;
}

/** «capitale_280_fino_al_2026-11-08» → «a 280 USDT»; un nome che non si riconosce si mostra pulito. */
export function nomeFase(nome: string): string {
  const m = /capitale_(\d+)(?:_(\d+))?/.exec(nome);
  if (m) return `fase a ${Number(m[1]).toLocaleString('it-IT')}${m[2] ? `,${m[2]}` : ''}`;
  if (nome.includes('conto_intero')) return 'fase a circa 5.000';
  return nome.replace(/_fino_al_.*/, '').replace(/_/g, ' ');
}

export function confrontoDemoPaper(
  paper: DatiRamo,
  demo: DatiRamo,
  fasi: DatiDemo['fasi'],
): RigaConfronto[] {
  const oggi = paper.stato?.aggiornato ? giornoUtc(paper.stato.aggiornato) : null;
  const rPaper = rendimentiGiornalieri(serieConOggi(paper), null);

  // le fasi del demo dalla più vecchia; quella in corso parte dal suo capitale (parti_da_zero apre da zero alla mezzanotte)
  const archiviate = Object.entries(fasi ?? {})
    .map(([nome, f]) => ({ nome, giorni: (f?.giorni ?? {}) as Giorni }))
    .filter((f) => Object.keys(f.giorni).length > 0)
    .sort((a, b) => (Object.keys(a.giorni).sort().pop() ?? '').localeCompare(Object.keys(b.giorni).sort().pop() ?? ''));
  const capitale = Number(demo.stato?.capitale_iniziale ?? 0) || null;
  const fasiTutte = [
    ...archiviate.map((f) => ({ fase: nomeFase(f.nome), r: rendimentiGiornalieri(f.giorni, null), date: Object.keys(f.giorni) })),
    { fase: null as string | null, r: rendimentiGiornalieri(serieConOggi(demo), capitale), date: Object.keys(serieConOggi(demo)) },
  ];
  const quante: Record<string, number> = {};
  for (const f of fasiTutte) for (const k of f.date) quante[k] = (quante[k] ?? 0) + 1;

  const rDemo: Record<string, { r: number | null; fase: string | null; nota: string | null }> = {};
  for (const f of fasiTutte) {
    for (const k of f.date) {
      const r = f.r[k];
      if (quante[k] > 1) {
        // giorno del cambio di capitale: vale solo il primo giorno della fase in corso (parte dal capitale, di notte)
        if (f.fase === null && r != null) rDemo[k] = { r, fase: null, nota: null };
        else if (!rDemo[k]) rDemo[k] = { r: null, fase: f.fase, nota: 'cambio di capitale' };
      } else if (r != null) {
        rDemo[k] = { r, fase: f.fase, nota: null };
      }
    }
  }

  const giorni = Array.from(new Set([...Object.keys(rPaper), ...Object.keys(rDemo)])).sort();
  const primoDemo = Object.keys(rDemo).sort()[0];
  return giorni
    .filter((k) => primoDemo && k >= primoDemo)
    .map((k) => {
      const p = rPaper[k] ?? null;
      const d = rDemo[k]?.r ?? null;
      return {
        giorno: k, paper: p, demo: d, differenza: p != null && d != null ? d - p : null,
        fase: rDemo[k]?.fase ?? null, nota: rDemo[k]?.nota ?? null, inCorso: k === oggi,
      };
    });
}

export interface RiassuntoConfronto {
  giorni: number;
  media: number | null;
  scartoTipico: number | null;
  demoComposto: number | null;
  paperComposto: number | null;
}

/** Sui giorni chiusi con tutti e due: la differenza media, quella senza segno e i due rendimenti composti. */
export function riassumi(righe: RigaConfronto[]): RiassuntoConfronto {
  const ok = righe.filter((r) => !r.inCorso && r.differenza != null && r.demo != null && r.paper != null);
  if (!ok.length) return { giorni: 0, media: null, scartoTipico: null, demoComposto: null, paperComposto: null };
  const somma = (f: (r: RigaConfronto) => number) => ok.reduce((a, r) => a + f(r), 0);
  return {
    giorni: ok.length,
    media: somma((r) => r.differenza!) / ok.length,
    scartoTipico: somma((r) => Math.abs(r.differenza!)) / ok.length,
    demoComposto: ok.reduce((a, r) => a * (1 + r.demo!), 1) - 1,
    paperComposto: ok.reduce((a, r) => a * (1 + r.paper!), 1) - 1,
  };
}

/** Gli allarmi accesi del demo (e del conto vero), dal più recente. */
export interface AllarmeVisibile {
  dove: 'demo' | 'secondo demo' | 'conto vero';
  tipo: string;
  ora: number | null;
  testo: string;
  monete: string[];
}

export function allarmiAccesi(
  demo: Pick<DatiDemo, 'allarme' | 'allarmi'>,
  contoVero: Pick<DatiContoVero, 'allarmi'>,
  demo2?: Pick<DatiDemo, 'allarme' | 'allarmi'>,
): AllarmeVisibile[] {
  const out: AllarmeVisibile[] = [];
  const delDemo = (dove: 'demo' | 'secondo demo', x: Pick<DatiDemo, 'allarme' | 'allarmi'>) => {
    if (x.allarme?.testo) {
      out.push({ dove, tipo: 'conto non vuoto da fermo', ora: x.allarme.ora ?? null, testo: x.allarme.testo,
        monete: x.allarme.posizioni ?? [] });
    }
    for (const [tipo, a] of Object.entries(x.allarmi ?? {})) {
      // il secondo demo usa i tipi del primo (bot/portafoglio/demo_binance.py): «decisione_g1» è la decisione della sua strategia
      const t = dove === 'secondo demo' && tipo === 'decisione_g1' ? 'decisione' : tipo;
      if (a?.testo) out.push({ dove, tipo: t, ora: a.ora ?? null, testo: a.testo, monete: a.monete ?? [] });
    }
  };
  delDemo('demo', demo);
  if (demo2) delDemo('secondo demo', demo2);
  for (const [tipo, a] of Object.entries(contoVero.allarmi ?? {})) {
    if (a?.testo) out.push({ dove: 'conto vero', tipo, ora: a.ora ?? null, testo: a.testo, monete: a.monete ?? [] });
  }
  return out.sort((a, b) => (b.ora ?? 0) - (a.ora ?? 0));
}

export const nomeMoneta = (s?: string) => (s ?? '').replace('USDT', '');

/** Le curve di tutte le strategie con i giorni (il conto vero no: è spento). */
export function useSerie(rami: Record<string, DatiRamo>): Record<string, Giorni> {
  return useMemo(() => {
    const out: Record<string, Giorni> = {};
    for (const s of STRATEGIE) {
      if (s.tipo === 'vero') continue;
      const d = rami[s.ramo];
      if (d) out[s.ramo] = serieConOggi(d);
    }
    return out;
  }, [rami]);
}
