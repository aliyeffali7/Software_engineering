import { useState } from "react";

import { api, type MechanicReport, type MonthReport, type ProductReport } from "../api";
import { BarList, GroupedColumnChart } from "../components/charts";
import { Empty, ErrorBox, PageHeader, useLoad } from "../components/ui";
import { money } from "../format";

const REVENUE = { name: "Gəlir", color: "var(--series-1)" };
const PROFIT = { name: "Mənfəət (FIFO)", color: "var(--series-2)" };

function compact(n: number) {
  return n >= 1000 ? `${(n / 1000).toFixed(n % 1000 === 0 ? 0 : 1)}k ₼` : `${Math.round(n)} ₼`;
}

/** US-13…US-15. Reports count only completed orders, by completion month (R10). */
export default function ReportsPage() {
  const [months, setMonths] = useState(6);
  const [monthly, e1] = useLoad(
    () => api.get<{ months: MonthReport[] }>("/reports/monthly/", { params: { months } }).then((r) => r.data.months),
    [months],
  );
  const [products, e2] = useLoad(
    () =>
      api
        .get<{ products: ProductReport[] }>("/reports/top-products/", { params: { months, limit: 8 } })
        .then((r) => r.data.products),
    [months],
  );
  const [mechanics, e3] = useLoad(
    () => api.get<{ mechanics: MechanicReport[] }>("/reports/mechanics/", { params: { months } }).then((r) => r.data.mechanics),
    [months],
  );

  const sum = (key: "revenue" | "profit" | "collected") =>
    (monthly ?? []).reduce((acc, m) => acc + Number(m[key]), 0);
  const orderCount = (monthly ?? []).reduce((acc, m) => acc + m.orders, 0);

  return (
    <>
      <PageHeader
        title="Hesabatlar"
        subtitle="Yalnız tamamlanmış sifarişlər, tamamlanma ayına görə (R10)"
        actions={
          <label className="row gap">
            <span className="muted">Dövr</span>
            <select value={months} onChange={(e) => setMonths(Number(e.target.value))} aria-label="Hesabat dövrü">
              <option value={3}>Son 3 ay</option>
              <option value={6}>Son 6 ay</option>
              <option value={12}>Son 12 ay</option>
            </select>
          </label>
        }
      />
      <ErrorBox message={e1 ?? e2 ?? e3} />

      {monthly && (
        <div className="kpis">
          <div className="kpi">
            <span className="muted">Gəlir</span>
            <strong>{money(sum("revenue"))}</strong>
          </div>
          <div className="kpi kpi-accent">
            <span className="muted">Mənfəət (FIFO)</span>
            <strong>{money(sum("profit"))}</strong>
          </div>
          <div className="kpi">
            <span className="muted">Yığılan ödəniş</span>
            <strong>{money(sum("collected"))}</strong>
          </div>
          <div className="kpi">
            <span className="muted">Tamamlanmış sifariş</span>
            <strong>{orderCount}</strong>
          </div>
        </div>
      )}

      <section className="card">
        <h2>Aylıq gəlir və mənfəət</h2>
        {monthly && (
          <>
            <GroupedColumnChart
              ariaLabel="Aylıq gəlir və mənfəət qrafiki"
              series={[REVENUE, PROFIT]}
              format={compact}
              groups={monthly.map((m) => ({
                label: m.label,
                values: [Number(m.revenue), Number(m.profit)],
                details: [`Sifariş: ${m.orders}`, `Maya dəyəri: ${money(m.cost)}`, `Yığılan ödəniş: ${money(m.collected)}`],
              }))}
            />
            <table className="table-compact">
              <thead>
                <tr>
                  <th>Ay</th>
                  <th className="num">Sifariş</th>
                  <th className="num">Gəlir</th>
                  <th className="num">Maya dəyəri</th>
                  <th className="num">Mənfəət</th>
                  <th className="num">Yığılan ödəniş</th>
                </tr>
              </thead>
              <tbody>
                {monthly.map((m) => (
                  <tr key={m.month}>
                    <td>{m.label}</td>
                    <td className="num">{m.orders}</td>
                    <td className="num">{money(m.revenue)}</td>
                    <td className="num muted">{money(m.cost)}</td>
                    <td className="num success">{money(m.profit)}</td>
                    <td className="num">{money(m.collected)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </section>

      <div className="grid-2">
        <section className="card">
          <h2>Ən çox satılan hissələr</h2>
          {products && products.length === 0 && <Empty>Bu dövrdə hissə satılmayıb.</Empty>}
          {products && products.length > 0 && (
            <BarList
              color="var(--series-1)"
              items={products.map((p) => ({
                label: p.name,
                sub: p.code,
                value: p.quantity,
                valueText: `${p.quantity} əd.`,
                details: `Satış ${money(p.revenue)} · mənfəət ${money(p.profit)}`,
              }))}
            />
          )}
        </section>
        <section className="card">
          <h2>Ustalar: tamamlanmış sifarişlər</h2>
          {mechanics && mechanics.length === 0 && <Empty>Bu dövrdə tamamlanmış sifariş yoxdur.</Empty>}
          {mechanics && mechanics.length > 0 && (
            <BarList
              color="var(--series-1)"
              items={mechanics.map((m) => ({
                label: m.mechanic,
                value: m.orders,
                valueText: `${m.orders} sifariş`,
                details: `İşçilik ${money(m.services)} · cəmi ${money(m.revenue)}`,
              }))}
            />
          )}
        </section>
      </div>
    </>
  );
}
