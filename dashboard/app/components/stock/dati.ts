'use client';

import { useEffect, useState } from 'react';
import { onValue, ref } from 'firebase/database';
import { firebaseReady, getRtdb } from '../../lib/firebase';
import type { Giorni } from '../comuni';

/**
 * I dati delle azioni su Firebase (`/azioni`), scritti dal servizio sulla macchina (stock/servizio/servizio_azioni.py) ogni 5 minuti: li
 * usano la riga di stato in cima a ogni pagina (Stato.tsx) e la pagina «Conto demo» (ContoDemo.tsx).
 */
export interface Posizione { simbolo?: string; quantita?: number | null; lato?: string; valore?: number | null; prezzo_medio?: number | null; guadagno?: number | null }
export interface OrdineDemo { simbolo?: string; lato?: string; tipo?: string; quantita?: number | null; eseguita?: number | null; prezzo_medio?: number | null; stato?: string; creato?: string; strategia?: string | null }
export interface Demo {
  fonte?: string; aggiornato?: number; valuta?: string; stato_conto?: string; valore?: number | null; contanti?: number | null;
  valore_ieri?: number | null; bloccato?: boolean; mercato_aperto?: boolean; prossima_apertura?: string; prossima_chiusura?: string;
  posizioni?: Record<string, Posizione>; ordini_oggi?: Record<string, OrdineDemo>;
}
/** Lo stato della regola sul VIX scritto dal servizio (stock/servizio/strategia_vix.py), un giro al giorno verso le 15:40 di New York. */
export interface StatoVix {
  giorno?: string; ora?: number; nota?: string; giorno_segnale?: string; vix?: number; premio?: number; acceso?: boolean;
  fonte_vix?: string; valore_conto?: number; prezzo_riferimento?: number; quote_attuali?: number;
  ordine?: { lato?: string; quantita?: number; stato?: string } | null;
}
export interface Azioni {
  battito?: number; soglia_battito_s?: number; demo?: Demo; demo_giorni?: Giorni;
  allarmi?: Record<string, { ora?: number; testo?: string } | null>;
  strategie?: { vix_premio?: StatoVix };
}

export function useAzioni(): { dati: Azioni | null; arrivato: boolean } {
  const [dati, setDati] = useState<Azioni | null>(null);
  const [arrivato, setArrivato] = useState(false);
  useEffect(() => {
    if (!firebaseReady) return undefined;
    return onValue(ref(getRtdb(), 'azioni'), (s) => { setDati((s.val() as Azioni) ?? null); setArrivato(true); },
      () => setArrivato(true));
  }, []);
  return { dati, arrivato };
}

/** Il colore di ogni prova, fisso (segue la prova, non l'ordine in pagina); gli stessi token delle strategie crypto. */
const COLORI: Record<number, string> = {
  34: 'var(--serie-1)', 20: 'var(--serie-2)', 50: 'var(--serie-3)', 56: 'var(--serie-4)', 88: 'var(--serie-5)', 96: 'var(--serie-6)',
  13: 'var(--serie-7)', 116: 'var(--serie-8)', 153: 'var(--serie-9)', 35: 'var(--serie-10)', 60: 'var(--serie-11)', 61: 'var(--serie-12)',
};
export const coloreDi = (numero: number) => COLORI[numero] ?? 'var(--text-faint)';
