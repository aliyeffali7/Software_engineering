import { useState } from "react";

/**
 * Small hand-made SVG charts (no chart library).
 * Rules followed: one y-axis, thin bars (≤ 24px) with a 4px rounded data end,
 * 2px gap between touching bars, recessive grid, legend for ≥ 2 series,
 * a hover/focus tooltip on every bar group, text in text colours only.
 */

export interface Series {
  name: string;
  color: string; // CSS colour or var(--…)
}

export interface Group {
  label: string;
  values: number[]; // one per series
  details?: string[]; // extra tooltip lines
}

const W = 760;
const H = 280;
const M = { top: 12, right: 8, bottom: 28, left: 64 };

function niceStep(max: number, ticks = 4) {
  if (max <= 0) return 1;
  const raw = max / ticks;
  const pow = 10 ** Math.floor(Math.log10(raw));
  const n = raw / pow;
  return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * pow;
}

/** Column with a 4px rounded top, square at the baseline. */
function columnPath(x: number, y: number, w: number, h: number) {
  const r = Math.min(4, h, w / 2);
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
}

export function Legend({ series }: { series: Series[] }) {
  return (
    <div className="legend">
      {series.map((s) => (
        <span key={s.name}>
          <i style={{ background: s.color }} />
          {s.name}
        </span>
      ))}
    </div>
  );
}

export function GroupedColumnChart({
  groups,
  series,
  format,
  ariaLabel,
}: {
  groups: Group[];
  series: Series[];
  format: (n: number) => string;
  ariaLabel: string;
}) {
  const [active, setActive] = useState<number | null>(null);
  const max = Math.max(0, ...groups.flatMap((g) => g.values));
  const step = niceStep(max);
  const top = Math.max(step, Math.ceil(max / step) * step);
  const plotW = W - M.left - M.right;
  const plotH = H - M.top - M.bottom;
  const band = plotW / Math.max(groups.length, 1);
  const barW = Math.min(24, (band * 0.6 - 2 * (series.length - 1)) / series.length);
  const groupW = barW * series.length + 2 * (series.length - 1);
  const y = (v: number) => M.top + plotH - (v / top) * plotH;
  const ticks = Array.from({ length: Math.round(top / step) + 1 }, (_, i) => i * step);

  return (
    <div className="chart">
      <Legend series={series} />
      <div className="chart-box">
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={ariaLabel}>
          {ticks.map((t) => (
            <g key={t}>
              <line x1={M.left} x2={W - M.right} y1={y(t)} y2={y(t)} className="grid" />
              <text x={M.left - 8} y={y(t) + 4} textAnchor="end" className="axis">
                {format(t)}
              </text>
            </g>
          ))}
          {groups.map((g, i) => {
            const x0 = M.left + i * band + (band - groupW) / 2;
            return (
              <g key={g.label}>
                {active === i && <rect x={M.left + i * band} y={M.top} width={band} height={plotH} className="hover-band" />}
                {g.values.map((v, s) => {
                  const h = Math.max(0, y(0) - y(v));
                  return h > 0 ? (
                    <path key={s} d={columnPath(x0 + s * (barW + 2), y(v), barW, h)} fill={series[s].color} />
                  ) : null;
                })}
                <text x={M.left + i * band + band / 2} y={H - 8} textAnchor="middle" className="axis">
                  {g.label}
                </text>
                <rect
                  x={M.left + i * band}
                  y={M.top}
                  width={band}
                  height={plotH + M.bottom}
                  fill="transparent"
                  tabIndex={0}
                  aria-label={`${g.label}: ${series.map((s, k) => `${s.name} ${format(g.values[k])}`).join(", ")}`}
                  onMouseEnter={() => setActive(i)}
                  onMouseLeave={() => setActive(null)}
                  onFocus={() => setActive(i)}
                  onBlur={() => setActive(null)}
                />
              </g>
            );
          })}
          <line x1={M.left} x2={W - M.right} y1={y(0)} y2={y(0)} className="baseline" />
        </svg>
        {active !== null && (
          <div
            className="tooltip"
            style={{ left: `${((M.left + active * band + band / 2) / W) * 100}%` }}
            role="status"
          >
            <b>{groups[active].label}</b>
            {series.map((s, k) => (
              <div key={s.name}>
                <i style={{ background: s.color }} />
                {s.name}: <b>{format(groups[active].values[k])}</b>
              </div>
            ))}
            {groups[active].details?.map((d) => (
              <div key={d} className="muted">
                {d}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export interface BarItem {
  label: string;
  sub?: string;
  value: number;
  valueText: string;
  details?: string;
}

/** Horizontal bars, one series: label on the left, value at the bar tip. */
export function BarList({ items, color }: { items: BarItem[]; color: string }) {
  const max = Math.max(1, ...items.map((i) => i.value));
  return (
    <ul className="barlist">
      {items.map((item) => (
        <li key={item.label} title={item.details} tabIndex={0} aria-label={`${item.label}: ${item.valueText}. ${item.details ?? ""}`}>
          <span className="barlist-label">
            {item.label}
            {item.sub && <span className="muted mono"> {item.sub}</span>}
          </span>
          <span className="barlist-track">
            <span className="barlist-bar" style={{ width: `calc((100% - 84px) * ${item.value / max})`, background: color }} />
            <span className="barlist-value">{item.valueText}</span>
          </span>
          {item.details && <span className="barlist-details muted">{item.details}</span>}
        </li>
      ))}
    </ul>
  );
}
