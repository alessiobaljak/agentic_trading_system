'use client';

import { useEffect, useState } from 'react';
import { onValue, ref } from 'firebase/database';
import { firebaseReady, getRtdb } from '../../lib/firebase';
import datiVeri from './demo2.json';

/**
 * I dati del secondo conto demo di Alpaca. Li scrive la macchina a ogni giro su Firebase `/azioni/demo2` (stock/demo2/macchina/); finché non
 * arrivano, quelli salvati nel repository (`demo2.json`, da `stock/demo2_dashboard.py`). Si tengono quelli con il GIRO più recente, a pari giorno
 * quelli della macchina (l'ora in cui un file è stato scritto non conta). Un numero che manca non si mostra.
 */
export interface Prossima { regola: string; testo: string; data: string | null }
export interface Passato { periodo: string; annuo: number; spy_annuo: number; discesa: number; spy_discesa: number; rende_piu: boolean; discesa_non_peggiore: boolean }
export interface Parte {
  chiave: string; numero: number; nome: string; simbolo: string; partenza: number; valore: number | null; guadagno: number | null;
  guadagno_pct: number | null; quote: number; dentro: boolean; voluta_dentro: boolean | null; prezzo: number | null; prezzo_del: string | null;
  investito: number | null; prestito: number; uguale_a: number[]; ferma: boolean; passato: Passato[]; chiusa?: string | null; prossima: Prossima;
  /** i soldi fermi fuori dal mercato, nel fondo BOXX (proprietario, 2 gennaio 2027); manca negli stati scritti prima */
  fondo?: { simbolo: string; quote: number; valore: number } | null;
}
export interface Ordine { data: string | null; ora_ny: string | null; simbolo: string | null; lato: string; quantita: number | null; prezzo: number | null; stato: string }
export interface DatiDemo2 {
  aggiornato: string; primo_giro: boolean; messaggio: string | null; ultimo_giro: string | null; prossimo_giro: string;
  conto: { valore: number | null; parti: number | null; partenza_parti: number; quante: number; contanti: number | null; debito_parti: number; interessi_al_giorno: number;
    spy: { pct: number; dal: string; al: string } | null; passato: Passato[]; leva: number };
  parti: Parte[]; ordini: Ordine[]; fonte: string; dove?: string;
  /** facoltativo: il valore di ogni parte a ogni giro, {giorno: {numero: valore}}; senza, i giorni sono solo quelli salvati nel repository */
  giorni?: Record<string, Record<string, number>>;
}

/** Firebase non salva gli elenchi vuoti né i valori nulli: qui tornano com'erano. */
function dallaMacchina(v: Partial<DatiDemo2> | null, salvati: DatiDemo2): DatiDemo2 | null {
  if (!v?.aggiornato || !v.conto || !v.parti?.length || (v.ultimo_giro ?? '') < (salvati.ultimo_giro ?? '')) return null;
  return {
    ...salvati, ...v, primo_giro: v.primo_giro ?? false, messaggio: v.messaggio ?? null, ultimo_giro: v.ultimo_giro ?? null,
    conto: { ...v.conto, quante: v.conto.quante ?? v.parti.length, spy: v.conto.spy ?? null, passato: v.conto.passato ?? [] },   // «quante» manca nel codice prima del 23/12
    parti: v.parti.map((p) => ({ ...p, uguale_a: p.uguale_a ?? [], passato: p.passato ?? [] })),
    ordini: v.ordini ?? [],
  };
}

const SALVATI = datiVeri as unknown as DatiDemo2;

export function useSecondoDemo(): DatiDemo2 {
  const [vivi, setVivi] = useState<DatiDemo2 | null>(null);
  useEffect(() => {
    if (!firebaseReady) return undefined;
    return onValue(ref(getRtdb(), 'azioni/demo2'), (x) => setVivi(dallaMacchina(x.val() as Partial<DatiDemo2> | null, SALVATI)), () => setVivi(null));
  }, []);
  return vivi ?? SALVATI;
}

/** Il giro atteso è passato? Dopo le 16:15 di New York del giorno del «prossimo giro» la pagina doveva già avere quello nuovo (solo quando
 *  gira la macchina, che scrive a ogni giro). `adesso` in secondi. */
export function giroSaltato(d: DatiDemo2, adesso: number): boolean {
  if (d.dove !== 'macchina') return false;
  const ny = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  }).format(new Date(adesso * 1000));
  return ny > `${d.prossimo_giro} 16:15`;
}
