'use client';

import { useEffect, useState } from 'react';

/**
 * Le domande che aspettano il proprietario (30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard, altrimenti con tutte
 * queste conversazioni rischio di perderle»). Le scrive ogni sessione in `domande/<area>.json`, la pagina le legge dal repository ogni cinque minuti: una
 * domanda nuova si vede senza ripubblicare il sito.
 */
export type AreaDomande = 'crypto' | 'azioni';
export interface Domanda { id: string; titolo: string; del: string; testo: string; punti?: string[]; consiglio: string; seNo: string; opzioni: string[]; quandoVuoi?: boolean }
export interface DaFare { titolo: string; dove: string; tempo: string; sblocca: string }
export interface Risposta { titolo: string; risposta: string; del: string; fatto: string }
export interface DomandeArea { aggiornato: string; domande: Domanda[]; daFareTitolo?: string; daFare: DaFare[]; risposte: Risposta[] }
type Tutte = Record<AreaDomande, DomandeArea | null>;

const BASE = 'https://raw.githubusercontent.com/alessiobaljak/agentic_trading_system/claude/brave-albattani-1b12fv/domande';
const OGNI_MS = 5 * 60_000;
let memoria: { dati: Tutte; letto: number; errore: boolean } = { dati: { crypto: null, azioni: null }, letto: 0, errore: false };
const ascolto = new Set<(m: typeof memoria) => void>();

async function leggi(): Promise<void> {
  memoria = { ...memoria, letto: Date.now() };
  const uno = async (a: AreaDomande): Promise<DomandeArea | null> => {
    const r = await fetch(`${BASE}/${a}.json`, { cache: 'no-store' });
    if (!r.ok) throw new Error(String(r.status));
    const x = (await r.json()) as Partial<DomandeArea>;
    return { aggiornato: x.aggiornato ?? '', domande: x.domande ?? [], daFareTitolo: x.daFareTitolo, daFare: x.daFare ?? [], risposte: x.risposte ?? [] };
  };
  const [crypto, azioni] = await Promise.allSettled([uno('crypto'), uno('azioni')]);
  memoria = {
    letto: Date.now(), errore: crypto.status === 'rejected' && azioni.status === 'rejected',
    dati: { crypto: crypto.status === 'fulfilled' ? crypto.value : memoria.dati.crypto, azioni: azioni.status === 'fulfilled' ? azioni.value : memoria.dati.azioni },
  };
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

/** Quante aspettano davvero: quelle «quando vuoi» non contano. */
export const inAttesa = (d: DomandeArea | null) => (d?.domande ?? []).filter((x) => !x.quandoVuoi).length;
