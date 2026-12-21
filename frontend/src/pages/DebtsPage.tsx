import { Link } from "react-router-dom";

import { api, type Debts } from "../api";
import { ClipboardList, HandCoins } from "lucide-react";

import { Empty, ErrorBox, Kpi, PageHeader, useLoad } from "../components/ui";
import { date, money, paymentClass } from "../format";

/** US-12. Every completed order the customer has not fully paid (R9). */
export default function DebtsPage() {
  const [data, error] = useLoad(() => api.get<Debts>("/payments/debts/").then((r) => r.data));

  return (
    <>
      <PageHeader title="Müştəri borcları" subtitle="Tamamlanmış, amma tam ödənilməmiş sifarişlər (R9)" />
      <ErrorBox message={error} />
      {data && (
        <>
          <div className="kpis kpis-2">
            <Kpi icon={HandCoins} tone="red" label="Ümumi borc" value={money(data.total_debt)} alert={Number(data.total_debt) > 0} />
            <Kpi icon={ClipboardList} tone="amber" label="Borclu sifarişlər" value={String(data.count)} />
          </div>
          <section className="card card-table">
            {data.orders.length === 0 ? (
              <Empty>Borc yoxdur, bütün sifarişlər ödənilib.</Empty>
            ) : (
              <table>
                <thead>
                  <tr>
                    <th>№</th>
                    <th>Müştəri</th>
                    <th>Telefon</th>
                    <th>Tamamlanıb</th>
                    <th>Vəziyyət</th>
                    <th className="num">Yekun</th>
                    <th className="num">Ödənilib</th>
                    <th className="num">Borc</th>
                  </tr>
                </thead>
                <tbody>
                  {data.orders.map((o) => (
                    <tr key={o.order}>
                      <td>
                        <Link to={`/orders/${o.order}`}>#{o.order}</Link>
                      </td>
                      <td>
                        {o.customer_name} <span className="plate">{o.plate}</span>
                      </td>
                      <td className="mono">{o.customer_phone}</td>
                      <td>{date(o.completed_at)}</td>
                      <td>
                        <span className={paymentClass[o.status]}>{o.status_label}</span>
                      </td>
                      <td className="num">{money(o.total)}</td>
                      <td className="num">{money(o.paid)}</td>
                      <td className="num danger">
                        <b>{money(o.debt)}</b>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </section>
        </>
      )}
    </>
  );
}
