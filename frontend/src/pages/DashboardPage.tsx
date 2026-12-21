import { Link } from "react-router-dom";

import { api, type Dashboard } from "../api";
import { Empty, ErrorBox, PageHeader, useLoad } from "../components/ui";
import { money } from "../format";

export default function DashboardPage() {
  const [data, error] = useLoad(() => api.get<Dashboard>("/dashboard/").then((r) => r.data));

  return (
    <>
      <PageHeader title="Panel" subtitle="Bu ayın vəziyyəti" />
      <ErrorBox message={error} />
      {data && (
        <>
          <div className="kpis">
            <Kpi label="Açıq sifarişlər" value={String(data.open_orders)} />
            <Kpi label="Bu ay gəlir" value={money(data.month_revenue)} />
            <Kpi label="Bu ay mənfəət (FIFO)" value={money(data.month_profit)} accent />
            <Kpi label="Anbarın dəyəri" value={money(data.stock_value)} />
            <Kpi label="Bu ay yığılan ödəniş" value={money(data.month_collected)} />
            <Kpi label="Müştərilərin borcu" value={money(data.customer_debt)} warn={Number(data.customer_debt) > 0} to="/debts" />
            <Kpi label="Tədarükçülərə borc" value={money(data.supplier_debt)} warn={Number(data.supplier_debt) > 0} />
          </div>

          <section className="card">
            <h2>Azalan məhsullar</h2>
            {data.low_stock.length === 0 ? (
              <Empty>Bütün məhsullardan kifayət qədər var.</Empty>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>Məhsul</th>
                    <th>Kod</th>
                    <th className="num">Qalıq</th>
                    <th className="num">Hədd</th>
                  </tr>
                </thead>
                <tbody>
                  {data.low_stock.map((p) => (
                    <tr key={p.id}>
                      <td>{p.name}</td>
                      <td className="mono">{p.code}</td>
                      <td className="num danger">{p.stock_quantity}</td>
                      <td className="num">{p.low_stock_threshold}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
            <Link to="/purchases" className="btn btn-ghost">
              Yeni alış əlavə et →
            </Link>
          </section>
        </>
      )}
    </>
  );
}

function Kpi({
  label,
  value,
  accent,
  warn,
  to,
}: {
  label: string;
  value: string;
  accent?: boolean;
  warn?: boolean;
  to?: string;
}) {
  const body = (
    <>
      <span className="muted">{label}</span>
      <strong>{value}</strong>
    </>
  );
  const cls = `kpi ${accent ? "kpi-accent" : ""} ${warn ? "kpi-warn" : ""}`;
  return to ? (
    <Link to={to} className={`${cls} kpi-link`}>
      {body}
    </Link>
  ) : (
    <div className={cls}>{body}</div>
  );
}
