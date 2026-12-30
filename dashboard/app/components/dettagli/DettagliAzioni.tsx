'use client';

import { useMemo, useState } from 'react';
import { discesaMassima, mesiDellaStrategia, profittoNelPeriodo, risultatiGiornalieri, type Periodo } from '../../lib/dettagli';
import { serieConOggi, spostaGiorno } from '../../lib/strategie';
import { CurveA100, Info, Pannello, Pesi, Riquadro, durataFa, giornoBreve, pct, punti, soldi, useAdesso, type SerieCurva } from '../comuni';
import { PassatoInNumeri } from '../stock/Archivio';
import ContoDemo from '../stock/ContoDemo';
import type { NotteDemo } from '../stock/dati';
import { AvvisoGiro, ContoSecondoDemo, StrategieDentro } from '../stock/SecondoDemo';
import { BORSA, PASSATO, STRATEGIE_AZIONI, inParole, useStrategieAzioni, type DefAzioni, type LineaPaper, type TutteLeAzioni } from '../stock/elenco';
import Andamento from './Andamento';
import { Cornice, Fatti, Ritratto, type VoceElenco } from './Cornice';
import MesePerMese from './MesePerMese';

/**
 * La pagina «Dettagli» delle azioni, speculare a quella crypto (Dettagli.tsx) e con gli stessi pezzi (30 dicembre 2026, il proprietario: «adatta anche
 * stock»). Legge i dati e i pannelli dei conti da `components/stock/`, che restano della sessione delle azioni; la cornice è comune.
 */
const CONFRONTO = 'confronto';
const VOCI: VoceElenco[] = [
  { id: CONFRONTO, nome: 'Tutte a confronto', gruppo: 'Insieme' },
  ...STRATEGIE_AZIONI.map((s) => ({ id: s.pagina, nome: s.breve, colore: s.colore, gruppo: s.tipo === 'demo' ? 'Ordini veri' : 'Paper' })),
];
const classe = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

/** Le prove la cui versione misurata in tabella non è quella che gira nel paper: i loro numeri del passato stanno solo in «Mese per mese». */
const ALTRA_VERSIONE = ['60', '60x2', '61', '61veloce', '13x2'];
const PASSATO_INFO: Record<string, string> = {
  demo1: 'Prima della partenza sul demo: la regola rifatta sui prezzi veri dello SPY, spese comprese, fino all\'11 dicembre 2026.',
  demo176: 'Prima della partenza: la strategia rifatta sui prezzi veri delle aste, fino all\'11 dicembre 2026. Il demo compra e vende a mercato: è normale che renda meno.',
  demo2: 'Prima della partenza: le quattro strategie insieme rifatte sui prezzi veri, a leva 2, con le spese e il prestito al 6,75% l\'anno, fino all\'11 dicembre 2026.',
};

/** Lo SPY negli stessi giorni della strategia, dalla sua partenza (null se manca un giorno). Lo usa anche la classifica di Strategie. */
export function borsaStessiGiorni(def: DefAzioni, tutte: TutteLeAzioni): number | null {
  if (def.pagina === 'demo2') return tutte.demo2.conto.spy ? tutte.demo2.conto.spy.pct / 100 : null;
  return tutte.di[def.ramo]?.linea?.borsa ?? null;
}

function UltimoCambio({ l }: { l: LineaPaper }) {
  const c = l.cambi[l.cambi.length - 1];
  if (l.posizioni.lunghi != null) {
    return (
      <Pannello titolo="L'ultima notte" destra={giornoBreve(Object.keys(l.giorni).sort().pop())}
        info="Le azioni si scelgono ogni sera e si chiudono tutte la mattina dopo: le posizioni sono nuove ogni giorno.">
        <div className="cr-riquadri">
          <Riquadro nome="Comprate" valore={l.posizioni.lunghi} />
          <Riquadro nome="Vendute" valore={l.posizioni.corti ?? 0} />
          {l.posizioni.leva ? <Riquadro nome="Leva" valore={l.posizioni.leva} /> : null}
        </div>
      </Pannello>
    );
  }
  return (
    <Pannello titolo="Ultimo cambio" destra={c ? giornoBreve(c.giorno) : null}>
      {!c ? <p className="cr-nota">Nessun cambio dalla partenza ({giornoBreve(l.partenza)}).</p> : (
        <dl className="dt-cambio">
          <div><dt>Prima</dt><dd>{inParole(c.prima)}</dd></div>
          <div><dt>Dopo</dt><dd>{inParole(c.dopo)}</dd></div>
          <div><dt>Cambi dalla partenza</dt><dd>{l.cambi.length}</dd></div>
        </dl>
      )}
    </Pannello>
  );
}

function NottiDemo({ dati }: { dati: NotteDemo }) {
  const ultime = [...(dati.notti ?? [])].reverse().slice(0, 10);
  return (
    <Pannello titolo="Le ultime notti" destra={<>in guadagno <b>{dati.buone ?? 0} su {dati.quante ?? 0}</b></>}
      info="«Alle aste»: gli stessi titoli e le stesse quantità ai prezzi ufficiali delle aste di chiusura e di apertura. La differenza è quello che costano gli ordini a mercato del conto demo. Senza le spese.">
      <div className="cr-riquadri">
        {ultime.map((n) => (
          <Riquadro key={n.chiusura} nome={`Uscita ${giornoBreve(n.uscita)}`} valore={pct(n.pct / 100)} cls={classe(n.pct / 100)}
            info={`${n.titoli} titoli. In dollari ${soldi(n.lordo, '$')}${n.aste == null ? '' : `, alle aste ${soldi(n.aste, '$')}`}.`} />
        ))}
      </div>
    </Pannello>
  );
}

function TutteAConfronto({ tutte }: { tutte: TutteLeAzioni }) {
  const { di } = tutte;
  const curve = useMemo<SerieCurva[]>(() => [
    ...STRATEGIE_AZIONI.filter((s) => s.nelGrafico).map((s) => ({ chiave: s.ramo, nome: s.breve, colore: s.colore, giorni: serieConOggi(di[s.ramo].dr) })),
    { chiave: 'borsa', nome: 'La borsa (SPY)', colore: 'var(--text-dim)', giorni: BORSA },
  ], [di]);
  const demo1 = di.azioni_demo1;
  return (
    <>
      <CurveA100 curve={curve} oggi={demo1.inCorso ? demo1.ultimo : null} periodi />
      <p className="cr-nota">Le varianti della stessa prova (13 ×2, 60 ×2, 61 veloce) non sono nel grafico: ognuna ha la sua pagina qui a fianco.</p>
    </>
  );
}

function Una({ def, tutte, adesso }: { def: DefAzioni; tutte: TutteLeAzioni; adesso: number }) {
  const [periodo, setPeriodo] = useState<Periodo>(30);
  const d = tutte.di[def.ramo];
  const m = d.metriche;
  // il giorno «in corso» dei grafici: quello di oggi solo per il primo demo a borsa aperta; gli altri hanno solo giorni chiusi
  const oggi = d.inCorso ? d.ultimo : d.ultimo ? spostaGiorno(d.ultimo, 1) : null;
  const profitto = profittoNelPeriodo(def, d.dr, oggi, periodo);
  const giorni = risultatiGiornalieri(def, d.dr, oggi, Infinity);
  const mesi = mesiDellaStrategia(def, d.dr, d.ultimo, PASSATO);
  const l = d.linea;
  const [demo1, demo2, demo176] = ['demo1', 'demo2', 'demo176'].map((p) => def.pagina === p);
  const pesi = l && l.posizioni.lunghi == null ? Object.fromEntries(Object.entries(l.posizioni).filter(([, w]) => Math.abs(w) > 1e-6)) : null;
  const borsa = borsaStessiGiorni(def, tutte);
  const v = tutte.azioni?.strategie?.vix_premio;
  const notte = demo176 ? tutte.azioni?.demo_notte : undefined;
  const aperte = tutte.demo2.parti.filter((p) => !p.chiusa || p.dentro);
  const tiene = demo1 ? (v?.quote_attuali ? `${v.quote_attuali.toLocaleString('it-IT')} quote di SPY` : 'contanti')
    : demo2 ? `${aperte.filter((p) => p.dentro).length} strategie su ${aperte.length} investite`
      : notte ? (notte.in_mano ? `${notte.in_mano.comprati} azioni comprate, ${notte.in_mano.venduti} vendute` : 'contanti')
        : inParole(l?.posizioni ?? {}).replace(/^in contanti$/, 'contanti');
  const frase = !d.dr.arrivato ? 'Lettura…' : d.dr.stato ? null
    : demo176 ? 'Non accesa: sul conto demo gli ordini costano più di quanto guadagna una notte. Si decide insieme.'
      : def.tipo === 'demo' ? 'Nessun dato ancora dal servizio sulla macchina.' : 'In attesa del primo giorno di calcolo.';

  return (
    <>
      {demo2 && <AvvisoGiro dati={tutte.demo2} adesso={adesso} />}
      <Ritratto nome={def.nome} colore={def.colore} tipo={def.tipo} descrizione={def.descrizione} valore={m.valore} unita="$" inizio={m.dallInizio} frase={frase}>
        {d.dr.stato && (
          <Fatti voci={[
            { nome: 'Partita con', valore: soldi(m.base, '$', 0), sotto: l ? `il ${giornoBreve(l.partenza)}` : m.primoGiorno ? `il ${giornoBreve(m.primoGiorno)}` : null },
            { nome: 'Tiene', valore: tiene },
            borsa != null && {
              nome: <>Contro la borsa<Info etichetta="che cosa vuol dire contro la borsa">La strategia meno lo SPY, il fondo delle 500 aziende americane più grandi, tenuto fermo negli stessi giorni.</Info></>,
              valore: m.dallInizio == null ? '—' : `${punti(m.dallInizio - borsa)} punti`, cls: m.dallInizio == null ? undefined : classe(m.dallInizio - borsa), sotto: `lo SPY ${pct(borsa)}`,
            },
            l && (l.spese >= 0 ? { nome: 'Spese pagate', valore: soldi(l.spese, '$') }
              : { nome: <>Interessi incassati<Info etichetta="che cosa sono gli interessi">Gli interessi sui contanti fermi, più grandi delle spese.</Info></>, valore: soldi(-l.spese, '$') }),
            notte?.totale_aste != null && { nome: 'Alle aste vere', valore: soldi(notte.totale_aste, '$'), sotto: `il demo ${soldi(notte.totale_stesse_notti, '$')}` },
            { nome: 'Aggiornata', valore: demo1 && m.aggiornato ? durataFa(adesso, m.aggiornato) : `al ${giornoBreve(d.ultimo)}` },
          ]} />
        )}
      </Ritratto>

      {profitto && (
        <Andamento def={def} profitto={profitto} giorni={giorni} discesa={discesaMassima(def, d.dr)} periodo={periodo} onPeriodo={setPeriodo}
          info={`Ogni giorno di borsa è sul giorno registrato prima; quello in corso è più chiaro. ${profitto.dalCapitale
            ? `La curva parte dal capitale (${soldi(profitto.punti[0].valore, '$', 0)}).` : `La curva parte dalla chiusura del ${giornoBreve(profitto.dal)}.`}`} />
      )}

      {l && (
        <div className="dt-due">
          {pesi && (
            <Pannello titolo="Le posizioni" info="Quanto del capitale c'è in ogni fondo; sopra il 100% in tutto vuol dire con soldi presi in prestito.">
              {Object.keys(pesi).length ? <Pesi pesi={pesi} comprate="Comprati" vendute="Venduti" /> : <p className="cr-nota">In contanti: nessun fondo in questo momento.</p>}
            </Pannello>
          )}
          <div className="dt-pila"><UltimoCambio l={l} /></div>
        </div>
      )}

      {notte?.notti?.length ? <NottiDemo dati={notte} /> : null}
      {demo2 && <StrategieDentro dati={tutte.demo2} />}
      {demo1 && <ContoDemo dati={tutte.azioni} />}
      {demo2 && <ContoSecondoDemo dati={tutte.demo2} />}

      {mesi && (
        <Pannello titolo="Mese per mese"
          info={PASSATO_INFO[def.pagina] ?? 'Prima della partenza nel paper: la strategia rifatta sui prezzi veri, spese comprese, fino all\'11 dicembre 2026 (le stesse serie del suo esame). Poi i giorni seguiti nel paper.'}>
          <MesePerMese dati={mesi} pieno={[0.12, 0.08]} chi={def.tipo === 'demo' ? 'demo' : 'paper'}
            avviso="Fra l'11 dicembre 2026 e la partenza mancano pochi giorni: non sono contati." />
        </Pannello>
      )}
      {def.numero != null && !ALTRA_VERSIONE.includes(def.pagina) && <PassatoInNumeri numero={def.numero} />}
    </>
  );
}

export default function DettagliAzioni({ pagina, onPagina }: { pagina: string | undefined; onPagina: (p: string) => void }) {
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const def = STRATEGIE_AZIONI.find((s) => s.pagina === pagina);
  return (
    <Cornice voci={VOCI} scelta={def?.pagina ?? CONFRONTO} onScelta={onPagina}>
      {def ? <Una key={def.ramo} def={def} tutte={tutte} adesso={adesso} /> : <TutteAConfronto tutte={tutte} />}
    </Cornice>
  );
}
