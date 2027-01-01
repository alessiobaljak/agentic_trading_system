'use client';

import { useEffect, useState } from 'react';
import { onValue, ref, serverTimestamp, update } from 'firebase/database';
import { firebaseReady, getRtdb } from './firebase';

/**
 * Le domande che aspettano il proprietario (30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard, altrimenti con tutte
 * queste conversazioni rischio di perderle»). Le scrive ogni sessione in `domande/<area>.json`, la pagina le legge dal repository ogni cinque minuti: una
 * domanda nuova si vede senza ripubblicare il sito. Le risposte si danno con un tocco (stesso giorno: «venga salvata e tu la leggi da qualche parte senza che la copio»).
 */
export type AreaDomande = 'crypto' | 'azioni' | 'forex';
const AREE: AreaDomande[] = ['crypto', 'azioni', 'forex'];
export interface Domanda { id: string; titolo: string; del: string; testo: string; punti?: string[]; consiglio: string; seNo: string; opzioni: string[]; quandoVuoi?: boolean }
export interface DaFare { titolo: string; dove: string; tempo: string; sblocca: string }
export interface Risposta { titolo: string; risposta: string; del: string; fatto: string }
export interface DomandeArea { aggiornato: string; domande: Domanda[]; daFareTitolo?: string; daFare: DaFare[]; risposte: Risposta[] }
type Tutte = Record<AreaDomande, DomandeArea | null>;

const BASE = 'https://raw.githubusercontent.com/alessiobaljak/agentic_trading_system/claude/brave-albattani-1b12fv/domande';
const OGNI_MS = 5 * 60_000;
let memoria: { dati: Tutte; letto: number; errore: boolean } = { dati: { crypto: null, azioni: null, forex: null }, letto: 0, errore: false };
const ascolto = new Set<(m: typeof memoria) => void>();

async function leggi(): Promise<void> {
  memoria = { ...memoria, letto: Date.now() };
  const uno = async (a: AreaDomande): Promise<DomandeArea | null> => {
    const r = await fetch(`${BASE}/${a}.json`, { cache: 'no-store' });
    if (!r.ok) throw new Error(String(r.status));
    const x = (await r.json()) as Partial<DomandeArea>;
    return { aggiornato: x.aggiornato ?? '', domande: x.domande ?? [], daFareTitolo: x.daFareTitolo, daFare: x.daFare ?? [], risposte: x.risposte ?? [] };
  };
  const lette = await Promise.allSettled(AREE.map(uno));
  const dati = { ...memoria.dati };
  lette.forEach((x, i) => { if (x.status === 'fulfilled') dati[AREE[i]] = x.value; });
  memoria = { letto: Date.now(), errore: lette.every((x) => x.status === 'rejected'), dati };
  ascolto.forEach((f) => f(memoria));
}

export function useDomande(): { dati: Tutte; errore: boolean } {
  const [stato, setStato] = useState(memoria);
  useEffect(() => {
    ascolto.add(setStato);
    setStato(memoria);
    const giro = () => { if (!document.hidden && Date.now() - memoria.letto > OGNI_MS) void leggi(); };
    giro();
    const t = setInterval(giro, 20_000);
    return () => { ascolto.delete(setStato); clearInterval(t); };
  }, []);
  return stato;
}

/* ------------------------------------------------------------------ le risposte date da qui */
export interface Data { scelta: string; ora: number }
export type DateDaQui = Partial<Record<AreaDomande, Record<string, Data>>>;

/**
 * Le risposte del forex stanno fra quelle delle crypto con `forex-` davanti: le regole di Firebase già pubblicate accettano solo crypto e azioni, e così il proprietario non deve ripubblicarle
 * (1° gennaio 2027). Lo stesso passaggio in scripts/leggi_risposte.py; nessuna domanda delle crypto può cominciare con `forex-` (tests/test_dashboard_agenti.py).
 */
const FOREX = 'forex-';
const ramoDi = (area: AreaDomande) => (area === 'forex' ? 'crypto' : area);
const chiaveDi = (area: AreaDomande, id: string) => (area === 'forex' ? FOREX + id : id);
const perArea = (x: Partial<Record<string, Record<string, Data>>>): DateDaQui => {
  const mie = Object.entries(x.crypto ?? {});
  return {
    crypto: Object.fromEntries(mie.filter(([k]) => !k.startsWith(FOREX))), azioni: x.azioni,
    forex: Object.fromEntries(mie.filter(([k]) => k.startsWith(FOREX)).map(([k, v]) => [k.slice(FOREX.length), v])),
  };
};

/** Le risposte salvate su Firebase (`/risposte/<area>/<id>`): le scrive solo il proprietario, le legge la sessione (scripts/leggi_risposte.py). */
export function useRisposteDate(): DateDaQui {
  const [date, setDate] = useState<DateDaQui>({});
  useEffect(() => {
    if (!firebaseReady) return undefined;
    return onValue(ref(getRtdb(), 'risposte'), (x) => setDate(perArea(x.val() ?? {})), () => setDate({}));
  }, []);
  return date;
}
/** Una risposta scritta a mano può essere lunga: Firebase ne accetta 240 lettere per voce, il resto va in voci accanto (`<id>--2`, `<id>--3`, `<id>--4`). Le stesse regole in scripts/leggi_risposte.py. */
const PEZZO = 240;
const PEZZI = 4;
export const RISPOSTA_MASSIMA = PEZZO * PEZZI;
const voce = (id: string, k: number) => (k === 0 ? id : `${id}--${k + 1}`);

/** La risposta a questa domanda, se è stata data dopo che è stata fatta (un identificativo riusato non prende quella di prima). */
export const rispostaDi = (d: Domanda, date: Record<string, Data> = {}): Data | undefined => {
  const r = date[d.id];
  if (!r || r.ora < Date.parse(`${d.del}T00:00:00Z`)) return undefined;
  let scelta = r.scelta;
  for (let k = 1; k < PEZZI && date[voce(d.id, k)]; k += 1) scelta += date[voce(d.id, k)].scelta;
  return { ...r, scelta };
};
/** Il testo a pezzi di 240, senza tagliare a metà un'emoji. */
const aPezzi = (testo: string): string[] => {
  const pezzi = [''];
  for (const c of testo) {
    if (pezzi[pezzi.length - 1].length + c.length > PEZZO) pezzi.push('');
    pezzi[pezzi.length - 1] += c;
  }
  return pezzi.slice(0, PEZZI);
};
const scrivi = (area: AreaDomande, id: string, testo: string | null) => {
  const voci: Record<string, unknown> = {};
  const pezzi = testo ? aPezzi(testo) : [];
  for (let k = 0; k < PEZZI; k += 1) voci[voce(chiaveDi(area, id), k)] = pezzi[k] ? { scelta: pezzi[k], ora: serverTimestamp() } : null;
  return update(ref(getRtdb(), `risposte/${ramoDi(area)}`), voci);
};
export const salvaRisposta = (area: AreaDomande, id: string, testo: string) => scrivi(area, id, testo.trim().replace(/\s+/g, ' ').slice(0, RISPOSTA_MASSIMA));
export const togliRisposta = (area: AreaDomande, id: string) => scrivi(area, id, null);

/** Le domande aperte: quelle senza risposta, prima le urgenti. È l'unico conto usato in tutta la dashboard. */
export const aperte = (d: DomandeArea | null, date: Record<string, Data> = {}): Domanda[] =>
  (d?.domande ?? []).filter((x) => !rispostaDi(x, date)).sort((a, b) => Number(!!a.quandoVuoi) - Number(!!b.quandoVuoi));
