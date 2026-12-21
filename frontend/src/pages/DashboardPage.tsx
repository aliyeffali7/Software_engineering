import {
  AlertTriangle,
  Banknote,
  Boxes,
  ClipboardList,
  HandCoins,
  TrendingUp,
  Truck,
  Wallet,
} from "lucide-react";
import { Link } from "react-router-dom";

import { api, type Dashboard, type MonthReport } from "../api";
import { GroupedColumnChart } from "../components/charts";
import { Empty, ErrorBox, Kpi, PageHeader, useLoad } from "../components/ui";
import { money } from "../format";

function compact(n: number) {
  return n >= 1000 ? `${(n / 1000).toFixed(n % 1000 === 0 ? 0 : 1)}k ₼` : `${Math.round(n)} ₼`;
}

export default function DashboardPage() {
  const [data, error] = useLoad(() => api.get<Dashboard>("/dashboard/").then((r) => r.data));
  const [months] = useLoad(() =>
    api.get<{ months: MonthReport[] }>("/reports/monthly/", { params: { months: 6 } }).then((r) => r.data.months),
  );

  return (
    <>
      <PageHeader title="Panel" subtitle="Bu ayın vəziyyəti və son 6 ayın gedişatı" />
      <ErrorBox message={error} />
      {data && (
        <>
          <div className="section-label">Bu ay</div>
          <div className="kpis">
            <Kpi icon={Banknote} tone="blue" label="Bu ay gəlir" value={money(data.month_revenue)} />
            <Kpi icon={TrendingUp} tone="green" label="Bu ay mənfəət (FIFO)" value={money(data.month_profit)} />
            <Kpi icon={Wallet} tone="blue" label="Bu ay yığılan ödəniş" value={money(data.month_collected)} />
            <Kpi icon={ClipboardList} tone="amber" label="Açıq sifarişlər" value={String(data.open_orders)} to="/orders" />
          </div>
          <div className="section-label">Balans</div>
          <div className="kpis kpis-3">
            <Kpi icon={Boxes} tone="slate" label="Anbarın dəyəri" value={money(data.stock_value)} to="/products" />
            <Kpi
              icon={HandCoins}
              tone="red"
              label="Müştərilərin borcu"
              value={money(data.customer_debt)}
              alert={Number(data.customer_debt) > 0}
              hint="Ətraflı bax →"
              to="/debts"
            />
            <Kpi
              icon={Truck}
              tone="red"
              label="Tədarükçülərə borc"
              value={money(data.supplier_debt)}
              alert={Number(data.supplier_debt) > 0}
              to="/suppliers"
            />
          </div>

          <div className="grid-dash">
            <section className="card">
              <div className="card-head">
                <h2>Gəlir və mənfəət</h2>
                <Link to="/reports" className="card-link">
                  Hesabatlar →
                </Link>
              </div>
              {months && (
                <GroupedColumnChart
                  ariaLabel="Son 6 ayın gəlir və mənfəət qrafiki"
                  series={[
                    { name: "Gəlir", color: "var(--series-1)" },
                    { name: "Mənfəət (FIFO)", color: "var(--series-2)" },
                  ]}
                  format={compact}
                  groups={months.map((m) => ({
                    label: m.label,
                    values: [Number(m.revenue), Number(m.profit)],
                    details: [`Sifariş: ${m.orders}`],
                  }))}
                />
              )}
            </section>

            <section className="card">
              <div className="card-head">
                <h2>
                  <AlertTriangle size={17} className="head-icon warn" aria-hidden /> Azalan məhsullar
                </h2>
                <Link to="/purchases" className="card-link">
                  Alış et →
                </Link>
              </div>
              {data.low_stock.length === 0 ? (
                <Empty>Bütün məhsullardan kifayət qədər var.</Empty>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Məhsul</th>
                      <th className="num">Qalıq</th>
                      <th className="num">Hədd</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.low_stock.map((p) => (
                      <tr key={p.id}>
                        <td>
                          {p.name}
                          <div className="mono muted">{p.code}</div>
                        </td>
                        <td className="num danger">{p.stock_quantity}</td>
                        <td className="num">{p.low_stock_threshold}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>
          </div>
        </>
      )}
    </>
  );
}
