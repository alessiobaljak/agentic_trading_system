'use client';

import { useMemo } from 'react';
import { serieConOggi } from '../../lib/strategie';
import {
  CurveA100, Pannello, SchedaBase, SchedaSenzaNumeri, TestaScheda, giornoBreve, oraItaliana, pct, punti, soldi, useAdesso,
  type SerieCurva,
} from '../comuni';
import { Curva } from '../strategie/ConfrontoBreve';
import { AvvisoGiro } from './SecondoDemo';
import { BORSA, STRATEGIE_AZIONI, defAzioni, inParole, useStrategieAzioni, type DatiAzioni, type DefAzioni, type TutteLeAzioni } from './elenco';

/**
 * La prima schermata delle azioni, speculare a quella crypto (components/strategie/Strategie.tsx; il proprietario, 24 dicembre 2026: «stock deve
 * essere speculare a crypto»): le strategie con ordini veri sui conti demo, il conto vero (che non c'è ancora), quelle solo calcolate nel paper, le
 * curve messe a 100 alla stessa data e il secondo demo contro la borsa.
 */
const DEMO2 = defAzioni('demo2')!;
const COLORE_BORSA = 'var(--text-dim)';
const cls = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

function Scheda({ def, d, tutte, adesso }: { def: DefAzioni; d: DatiAzioni; tutte: TutteLeAzioni; adesso: number }) {
  if (!d.dr.stato) {
    return (
      <SchedaSenzaNumeri nome={def.nome} colore={def.colore} tipo={def.tipo} descrizione={def.descrizione}
        testo={!d.dr.arrivato ? 'Lettura in corso…' : def.pagina === 'demo176' ? 'Non accesa: sul conto demo gli ordini costano più di quanto guadagna una notte. Si decide insieme.' : def.tipo === 'demo' ? 'Nessun dato ancora dal servizio sulla macchina.'
          : 'In attesa del primo giorno di calcolo.'} />
    );
  }
  const capitale = d.dr.stato.capitale_iniziale ?? 10_000;
  const v = tutte.azioni?.strategie?.vix_premio;
  const cambio = d.linea?.cambi[d.linea.cambi.length - 1];
  const aperte = tutte.demo2.parti.filter((p) => !p.chiusa || p.dentro);
  const demo1 = def.pagina === 'demo1';
  const demo2 = def.pagina === 'demo2';
  const notte = def.pagina === 'demo176' ? tutte.azioni?.demo_notte : undefined;
  return (
    <SchedaBase
      nome={def.nome} colore={def.colore} tipo={def.tipo} descrizione={def.descrizione} linkDettagli={`#azioni/dettagli/${def.pagina}`}
      unita="$" metriche={d.metriche} adesso={adesso} etichettaOggi={d.etichettaOggi}
      aggiornatoTesto={demo1 ? undefined : demo2 ? `ultimo giro ${giornoBreve(d.ultimo)}` : notte ? `ultima notte ${giornoBreve(d.ultimo)}` : `calcolata fino al ${giornoBreve(d.ultimo)}`}
      posizioni={demo1 ? <span><b>{v?.quote_attuali ? `${v.quote_attuali.toLocaleString('it-IT')} quote di SPY` : 'In contanti'}</b></span>
        : demo2 ? <span><b>{aperte.filter((p) => p.dentro).length} strategie su {aperte.length} investite</b></span>
        : notte ? <span><b>{notte.in_mano ? `${notte.in_mano.comprati} azioni comprate e ${notte.in_mano.venduti} vendute` : 'In contanti'}</b></span>
          : <span><b>{inParole(d.linea?.posizioni ?? {}).replace(/^./, (x) => x.toUpperCase())}</b></span>}
      ultimoRibilancio={demo1 ? (v?.ora ? { etichetta: 'Ultima decisione', testo: `${oraItaliana(v.ora)}${v.giorno_segnale ? ` (${v.acceso ? 'dentro' : 'fuori'})` : ''}` } : null)
        : demo2 ? { etichetta: 'Prossimo giro', testo: giornoBreve(tutte.demo2.prossimo_giro.slice(0, 10)) }
          : cambio ? { etichetta: 'Ultimo cambio', testo: `${giornoBreve(cambio.giorno)} (${inParole(cambio.dopo)})` } : null}
      partenza={<>Partita con <b>{soldi(capitale, '$', 0)}</b>{def.tipo === 'paper' ? ' virtuali' : ''}{d.linea ? ` il ${giornoBreve(d.linea.partenza)}` : ''}</>}
      righeExtra={<>
        {notte && <span>Notti in guadagno: {notte.buone ?? 0} su {notte.quante ?? 0}</span>}
        {notte?.totale_aste != null && <span>Alle aste vere, stesse notti: {soldi(notte.totale_aste, '$')} invece di {soldi(notte.totale_stesse_notti, '$')}</span>}
        {demo2 && aperte.map((p) => (
          <span key={p.chiave}>{p.numero} · {p.nome}: <span className={cls(p.guadagno_pct)} style={{ fontWeight: 650 }}>{p.guadagno_pct == null ? '—' : pct(p.guadagno_pct / 100)}</span> {p.dentro ? `(${p.simbolo})` : '(fuori)'}</span>
        ))}
        {demo2 && tutte.demo2.conto.spy && <span>La borsa negli stessi giorni: {pct(tutte.demo2.conto.spy.pct / 100)}</span>}
        {d.linea?.borsa != null && <span>La borsa negli stessi giorni: {pct(d.linea.borsa)}</span>}
      </>}
    />
  );
}

/** Il conto vero delle azioni non esiste: la scheda lo dice, nello stesso posto di quella crypto. */
function ContoVero() {
  return (
    <article className="cr-scheda" data-tipo="vero">
      <TestaScheda nome="Conto vero" colore="var(--serie-7)" tipo="vero"
        descrizione="Le azioni con soldi veri: si decide insieme quale strategia, su quale conto e con quanti soldi." />
      <div className="cr-spento"><span className="dot" aria-hidden="true" />Non c&apos;è ancora</div>
      <div className="cr-righe">
        <span><b>Perché:</b> le azioni lavorano solo sui due conti demo e nel paper.</span>
        <span>Parte solo se lo chiedi tu, in modo esplicito.</span>
      </div>
    </article>
  );
}

/** Il secondo demo contro la borsa, come «G1 demo contro G1 paper» delle crypto. */
function ControLaBorsa({ d, tutte }: { d: DatiAzioni; tutte: TutteLeAzioni }) {
  const spy = tutte.demo2.conto.spy;
  const serie = serieConOggi(d.dr);
  const date = Object.keys(serie).sort();
  const base = d.dr.stato?.capitale_iniziale ?? 0;
  if (!spy || !date.length || !(base > 0) || d.metriche.dallInizio == null) return null;
  const inizio = BORSA[date[0]];
  const curva = date.map((g, i) => ({
    giorno: g, demo: serie[g] / base - 1, paper: i === date.length - 1 ? spy.pct / 100 : inizio && BORSA[g] ? BORSA[g] / inizio - 1 : null,
  }));
  const c = { partenza: date[0], curva };
  const valori = curva.flatMap((r) => [r.demo, r.paper]).filter((x): x is number => x != null);
  const dominio: [number, number] = [Math.min(0, ...valori), Math.max(0, ...valori)];
  const demo = d.metriche.dallInizio;
  const borsa = spy.pct / 100;
  return (
    <Pannello titolo="Secondo demo contro la borsa">
      <p className="cr-sotto">Dal {giornoBreve(spy.dal)}, partenza del demo, al {giornoBreve(spy.al)}. La borsa è lo SPY tenuto fermo, senza leva.</p>
      <div className="cr-confronto">
        <div className="cr-confronto-voce">
          <div className="cr-confronto-nome"><span className="cr-chiave" style={{ background: DEMO2.colore }} />Secondo demo</div>
          <div className={`cr-confronto-num ${cls(demo) ?? ''}`}>{pct(demo)}</div>
          <Curva c={c} chiave="demo" colore={DEMO2.colore} nome="Secondo demo" dominio={dominio} />
        </div>
        <div className="cr-confronto-voce">
          <div className="cr-confronto-nome"><span className="cr-chiave" style={{ background: COLORE_BORSA }} />La borsa (SPY)</div>
          <div className={`cr-confronto-num ${cls(borsa) ?? ''}`}>{pct(borsa)}</div>
          <Curva c={c} chiave="paper" colore={COLORE_BORSA} nome="La borsa" dominio={dominio} />
        </div>
        <div className="cr-confronto-voce cr-confronto-diff">
          <div className="cr-confronto-nome">Differenza</div>
          <div className={`cr-confronto-num ${cls(demo - borsa) ?? ''}`}>{punti(demo - borsa)} <small>punti</small></div>
        </div>
      </div>
    </Pannello>
  );
}

export default function Strategie() {
  const adesso = useAdesso();
  const tutte = useStrategieAzioni(adesso);
  const { di } = tutte;
  const curve = useMemo<SerieCurva[]>(() => [
    ...STRATEGIE_AZIONI.filter((s) => s.nelGrafico).map((s) => ({ chiave: s.ramo, nome: s.breve, colore: s.colore, giorni: serieConOggi(di[s.ramo].dr) })),
    { chiave: 'borsa', nome: 'La borsa (SPY)', colore: COLORE_BORSA, giorni: BORSA },
  ], [di]);
  const demo1 = di.azioni_demo1;

  return (
    <>
      <h2 className="cr-gruppo-titolo">Ordini veri <span>sui due conti demo di Alpaca (soldi finti) e sul conto vero</span></h2>
      <AvvisoGiro dati={tutte.demo2} adesso={adesso} />
      <div className="cr-griglia-veri">
        {STRATEGIE_AZIONI.filter((s) => s.tipo === 'demo').map((s) => <Scheda key={s.ramo} def={s} d={di[s.ramo]} tutte={tutte} adesso={adesso} />)}
        <ContoVero />
      </div>

      <h2 className="cr-gruppo-titolo">Paper <span>solo calcoli con i prezzi veri, 10.000 dollari virtuali ciascuna</span></h2>
      <div className="cr-griglia">
        {STRATEGIE_AZIONI.filter((s) => s.tipo === 'paper').map((s) => <Scheda key={s.ramo} def={s} d={di[s.ramo]} tutte={tutte} adesso={adesso} />)}
      </div>

      <CurveA100 curve={curve} oggi={demo1.inCorso ? demo1.ultimo : null} periodi />

      <ControLaBorsa d={di[DEMO2.ramo]} tutte={tutte} />

      <p className="cr-piede-pagina">
        Le azioni hanno un valore al giorno, alla chiusura della borsa di New York (il primo demo ogni 5 minuti) · «Giorni in guadagno»: i giorni chiusi
        sopra il giorno prima · Le varianti della stessa prova stanno nelle schede e in Dettagli, non nel grafico
      </p>
    </>
  );
}
