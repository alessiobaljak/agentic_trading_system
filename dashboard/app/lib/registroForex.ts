'use client';

import { useEffect, useState } from 'react';

/**
 * Le prove del forex, lette dal loro registro nel repository (`forex/REGISTRO.md`) ogni dieci minuti: una prova nuova si vede senza ripubblicare la dashboard (1° gennaio 2027).
 * Le parole dell'esito le scrive la sessione del forex sempre uguali: «esame intero: passa / no», «2025-2026: passa / non passa», «ferma per il dato».
 */
export type EsitoForex = 'passa' | 'no' | 'ferma' | 'conferma' | 'in corso';
export interface ProvaForex { numero: number; data: string; idea: string; tipo: string; esito: EsitoForex; perche: string; chiusi: 'passa' | 'non passa' | null }
export interface RegistroForex { prove: ProvaForex[]; letto: boolean; errore: boolean }

const FILE = 'https://raw.githubusercontent.com/alessiobaljak/agentic_trading_system/claude/brave-albattani-1b12fv/forex/REGISTRO.md';
const pulito = (t: string) => t.replace(/\*\*|`/g, '').trim();

export function leggiRegistro(testo: string): ProvaForex[] {
  return testo.split('\n').flatMap((riga) => {
    const c = riga.replace(/^\|/, '').replace(/\|\s*$/, '').split(/(?<!\\)\|/).map((x) => x.trim());
    if (c.length < 8 || !/^\d+$/.test(c[0])) return [];
    const stato = c[6];
    const detto = c.slice(7).join(' ');
    const esito: EsitoForex = /ferma/i.test(stato) ? 'ferma' : /esame intero: passa/i.test(detto) ? 'passa' : /esame intero: no/i.test(detto) ? 'no' : /non (è )?confermata|non regge/i.test(detto) ? 'no' : /confermata/i.test(detto) ? 'conferma' : 'in corso';
    const chiusi: ProvaForex['chiusi'] = /2025-2026: non passa/i.test(detto) ? 'non passa' : /2025-2026: passa/i.test(detto) ? 'passa' : null;
    const perche = pulito(detto).replace(/^non passa;?\s*/i, '').replace(/esame intero: (no|passa)[:;,]?\s*/i, '').split(/\.\s/)[0];
    return [{ numero: Number(c[0]), data: c[1], idea: pulito(c[2]), tipo: c[3], esito, perche: perche.length > 190 ? `${perche.slice(0, 186).replace(/\s+\S*$/, '')}…` : perche, chiusi }];
  }).sort((a, b) => b.numero - a.numero);
}

let memoria: RegistroForex = { prove: [], letto: false, errore: false };
let quando = 0;
const ascolto = new Set<(m: RegistroForex) => void>();

async function rileggi(): Promise<void> {
  quando = Date.now();
  try {
    const r = await fetch(FILE, { cache: 'no-store' });
    if (!r.ok) throw new Error(String(r.status));
    memoria = { prove: leggiRegistro(await r.text()), letto: true, errore: false };
  } catch {
    memoria = { ...memoria, errore: true };
    quando = Date.now() - 9 * 60_000;                      // si riprova fra un minuto
  }
  ascolto.forEach((f) => f(memoria));
}

export function useRegistroForex(): RegistroForex {
  const [stato, setStato] = useState(memoria);
  useEffect(() => {
    ascolto.add(setStato);
    setStato(memoria);
    const giro = () => { if (!document.hidden && Date.now() - quando > 10 * 60_000) void rileggi(); };
    giro();
    const t = setInterval(giro, 20_000);
    return () => { ascolto.delete(setStato); clearInterval(t); };
  }, []);
  return stato;
}
