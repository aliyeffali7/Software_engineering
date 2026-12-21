import { useState, type FormEvent } from "react";

import { api, type Product, type Purchase, type Supplier } from "../api";
import { Plus } from "lucide-react";

import { Empty, ErrorBox, FormCard, PageHeader, useAction, useLoad } from "../components/ui";
import { date, money } from "../format";

interface Line {
  product: string;
  quantity: string;
  unit_cost: string;
}

const NEW_LINE: Line = { product: "", quantity: "1", unit_cost: "" };

export default function PurchasesPage() {
  const [purchases, error, reload] = useLoad(() => api.get<Purchase[]>("/warehouse/purchases/").then((r) => r.data));
  const action = useAction();
  const [showForm, setShowForm] = useState(false);

  async function pay(p: Purchase) {
    const amount = window.prompt(`Qaimə #${p.id}: nə qədər ödənilir? (qalan borc ${money(p.debt)})`, p.debt);
    if (!amount) return;
    if (await action.run(() => api.post(`/warehouse/purchases/${p.id}/pay/`, { amount }))) reload();
  }

  async function cancel(p: Purchase) {
    if (!window.confirm(`Qaimə #${p.id} ləğv edilsin? Məhsullar anbardan çıxacaq.`)) return;
    if (await action.run(() => api.post(`/warehouse/purchases/${p.id}/cancel/`))) reload();
  }

  return (
    <>
      <PageHeader
        title="Alışlar (qaimə)"
        subtitle="Hər sətir anbarda yeni partiya yaradır. Ödənilməyən hissə tədarükçüyə borcdur (R6)."
        actions={
          !showForm && (
            <button className="btn btn-primary" onClick={() => setShowForm(true)}>
              <Plus size={16} /> Yeni alış
            </button>
          )
        }
      />
      {showForm && (
        <NewPurchaseForm
          onClose={() => setShowForm(false)}
          onCreated={() => {
            setShowForm(false);
            reload();
          }}
        />
      )}
      <ErrorBox message={error || action.error} />
      <section className="card card-table">
        {purchases?.length === 0 && <Empty>Alış yoxdur.</Empty>}
        {!!purchases?.length && (
          <table>
            <thead>
              <tr>
                <th>№</th>
                <th>Tədarükçü</th>
                <th>Tarix</th>
                <th>Sətirlər</th>
                <th className="num">Məbləğ</th>
                <th className="num">Ödənilib</th>
                <th className="num">Borc</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {purchases.map((p) => (
                <tr key={p.id} className={p.status === "CANCELLED" ? "muted strike" : ""}>
                  <td>
                    <strong>#{p.id}</strong>
                    {p.invoice_no && <div className="muted small">{p.invoice_no}</div>}
                  </td>
                  <td>{p.supplier_name}</td>
                  <td>{date(p.created_at)}</td>
                  <td className="small">
                    {p.lines.map((l) => (
                      <div key={l.id} className="line-item">
                        {l.product_name} <span className="muted">× {l.quantity} · {money(l.unit_cost)}</span>
                      </div>
                    ))}
                  </td>
                  <td className="num">{money(p.total)}</td>
                  <td className="num">{money(p.paid_amount)}</td>
                  <td className={`num ${Number(p.debt) > 0 ? "danger" : ""}`}>{money(p.debt)}</td>
                  <td className="actions">
                    {p.status === "ACTIVE" ? (
                      <>
                        {Number(p.debt) > 0 && (
                          <button className="btn btn-sm" onClick={() => pay(p)}>
                            Ödə
                          </button>
                        )}
                        <button className="btn btn-sm btn-soft-danger" onClick={() => cancel(p)}>
                          Ləğv
                        </button>
                      </>
                    ) : (
                      <span className="badge badge-cancel">Ləğv edilib</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}

function NewPurchaseForm({ onCreated, onClose }: { onCreated: () => void; onClose: () => void }) {
  const [suppliers] = useLoad(() => api.get<Supplier[]>("/warehouse/suppliers/").then((r) => r.data));
  const [products] = useLoad(() => api.get<Product[]>("/warehouse/products/").then((r) => r.data));
  const [supplier, setSupplier] = useState("");
  const [invoiceNo, setInvoiceNo] = useState("");
  const [paid, setPaid] = useState("0");
  const [lines, setLines] = useState<Line[]>([{ ...NEW_LINE }]);
  const action = useAction();

  const total = lines.reduce((sum, l) => sum + Number(l.quantity || 0) * Number(l.unit_cost || 0), 0);
  const setLine = (i: number, patch: Partial<Line>) => setLines(lines.map((l, j) => (j === i ? { ...l, ...patch } : l)));

  async function submit(e: FormEvent) {
    e.preventDefault();
    const ok = await action.run(() =>
      api.post("/warehouse/purchases/", {
        supplier: Number(supplier),
        invoice_no: invoiceNo,
        paid_amount: paid || "0",
        lines: lines.map((l) => ({ product: Number(l.product), quantity: Number(l.quantity), unit_cost: l.unit_cost })),
      }),
    );
    if (ok) {
      setLines([{ ...NEW_LINE }]);
      setPaid("0");
      setInvoiceNo("");
      onCreated();
    }
  }

  return (
    <FormCard title="Yeni alış" onClose={onClose} onSubmit={submit}>
      <ErrorBox message={action.error} />
      <div className="form-grid">
        <label>
          Tədarükçü
          <select value={supplier} onChange={(e) => setSupplier(e.target.value)} required>
            <option value="">Seçin…</option>
            {suppliers?.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Qaimə №
          <input value={invoiceNo} onChange={(e) => setInvoiceNo(e.target.value)} />
        </label>
      </div>
      {lines.map((line, i) => (
        <div className="row gap add-row" key={i}>
          <select value={line.product} onChange={(e) => setLine(i, { product: e.target.value })} required>
            <option value="">Məhsul…</option>
            {products?.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.code})
              </option>
            ))}
          </select>
          <input type="number" min="1" placeholder="Say" value={line.quantity} onChange={(e) => setLine(i, { quantity: e.target.value })} required />
          <input type="number" min="0" step="0.01" placeholder="Alış qiyməti" value={line.unit_cost} onChange={(e) => setLine(i, { unit_cost: e.target.value })} required />
          {lines.length > 1 && (
            <button type="button" className="btn-link danger" onClick={() => setLines(lines.filter((_, j) => j !== i))}>
              ✕
            </button>
          )}
        </div>
      ))}
      <button type="button" className="btn btn-ghost" onClick={() => setLines([...lines, { ...NEW_LINE }])}>
        + Sətir
      </button>
      <div className="row gap purchase-footer">
        <span>
          Cəm: <b>{money(total)}</b>
        </span>
        <label className="inline">
          İndi ödənilən
          <input type="number" min="0" step="0.01" value={paid} onChange={(e) => setPaid(e.target.value)} />
        </label>
        <span>
          Borc: <b className={total - Number(paid || 0) > 0 ? "danger" : ""}>{money(total - Number(paid || 0))}</b>
        </span>
        <button className="btn btn-primary" disabled={action.busy}>
          Alışı yaz
        </button>
      </div>
    </FormCard>
  );
}
