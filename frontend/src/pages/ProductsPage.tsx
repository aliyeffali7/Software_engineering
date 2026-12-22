import { Fragment, useState, type FormEvent } from "react";

import { api, type Batch, type Product } from "../api";
import { Plus } from "lucide-react";

import { Empty, ErrorBox, FormCard, PageHeader, SearchBox, useAction, useLoad } from "../components/ui";
import { date, money } from "../format";

const EMPTY = { name: "", code: "", sell_price: "", low_stock_threshold: "2" };

export default function ProductsPage() {
  const [q, setQ] = useState("");
  const [products, error, reload] = useLoad(
    () => api.get<Product[]>("/warehouse/products/", { params: { q: q || undefined } }).then((r) => r.data),
    [q],
  );
  const [open, setOpen] = useState<number | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Product | null>(null);
  const action = useAction();

  function openForm(product: Product | null) {
    setEditing(product);
    setForm(product ? { ...product, low_stock_threshold: String(product.low_stock_threshold) } : EMPTY);
    action.setError(null);
    setShowForm(true);
    window.scrollTo({ top: 0, behavior: "smooth" }); // the form opens above a long table
  }

  async function submit(e: FormEvent) {
    e.preventDefault();
    const { name, code, sell_price, low_stock_threshold } = form;
    const body = { name, code, sell_price, low_stock_threshold };
    if (
      await action.run(() =>
        editing ? api.patch(`/warehouse/products/${editing.id}/`, body) : api.post("/warehouse/products/", body),
      )
    ) {
      setShowForm(false);
      reload();
    }
  }

  return (
    <>
      <PageHeader
        title="Anbar"
        subtitle="Hissələr partiyalarla saxlanılır, çıxış ən köhnə partiyadan olur (FIFO, R2)"
        actions={
          !showForm && (
            <button className="btn btn-primary" onClick={() => openForm(null)}>
              <Plus size={16} /> Yeni məhsul
            </button>
          )
        }
      />

      {showForm && (
      <FormCard title={editing ? `Məhsulu düzəlt: ${editing.name}` : "Yeni məhsul"} onClose={() => setShowForm(false)} onSubmit={submit} className="form-grid">
        <ErrorBox message={action.error} />
        <label>
          Ad
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        </label>
        <label>
          Kod (unikal)
          <input value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} required />
        </label>
        <label>
          Satış qiyməti
          <input type="number" step="0.01" min="0" value={form.sell_price} onChange={(e) => setForm({ ...form, sell_price: e.target.value })} required />
        </label>
        <label>
          Azalma həddi
          <input type="number" min="0" value={form.low_stock_threshold} onChange={(e) => setForm({ ...form, low_stock_threshold: e.target.value })} required />
        </label>
        <div className="span-2">
          <button className="btn btn-primary" disabled={action.busy}>
            {editing ? "Yadda saxla" : "Əlavə et"}
          </button>
          <span className="muted"> Stok yalnız alış (qaimə) ilə artır.</span>
        </div>
      </FormCard>
      )}

      <div className="toolbar">
        <SearchBox placeholder="Ad və ya kod" value={q} onChange={setQ} />
      </div>
      <ErrorBox message={error} />
      <section className="card card-table">
        {products?.length === 0 && <Empty>Məhsul yoxdur.</Empty>}
        {!!products?.length && (
          <table>
            <thead>
              <tr>
                <th>Məhsul</th>
                <th>Kod</th>
                <th className="num">Satış</th>
                <th className="num">Qalıq</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {products.map((p) => (
                <Fragment key={p.id}>
                  <tr>
                    <td>{p.name}</td>
                    <td className="mono">{p.code}</td>
                    <td className="num">{money(p.sell_price)}</td>
                    <td className="num">
                      <span className={`qty ${p.is_low_stock ? "qty-low" : ""}`}>
                        {p.stock_quantity} {p.unit}
                      </span>
                    </td>
                    <td className="actions">
                      <button className="btn-link" onClick={() => openForm(p)} aria-label={`Düzəlt: ${p.name}`}>
                        Düzəlt
                      </button>{" "}
                      <button className="btn-link" onClick={() => setOpen(open === p.id ? null : p.id)}>
                        {open === p.id ? "Gizlət" : "Partiyalar"}
                      </button>
                    </td>
                  </tr>
                  {open === p.id && (
                    <tr className="sub-row">
                      <td colSpan={5}>
                        <Batches product={p} onChange={reload} />
                      </td>
                    </tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}

function Batches({ product, onChange }: { product: Product; onChange: () => void }) {
  const [batches, error, reload] = useLoad(
    () => api.get<Batch[]>(`/warehouse/products/${product.id}/batches/`).then((r) => r.data),
    [product.id],
  );
  const [qty, setQty] = useState("1");
  const action = useAction();

  async function writeOff(e: FormEvent) {
    e.preventDefault();
    const ok = await action.run(() =>
      api.post(`/warehouse/products/${product.id}/write-off/`, { quantity: Number(qty), note: "Silinmə" }),
    );
    if (ok) {
      reload();
      onChange();
    }
  }

  return (
    <div className="batches">
      <ErrorBox message={error || action.error} />
      {batches?.length === 0 && <Empty>Hələ alış olmayıb.</Empty>}
      {!!batches?.length && (
        <table>
          <thead>
            <tr>
              <th>Partiya</th>
              <th>Tarix</th>
              <th>Qaimə</th>
              <th className="num">Alış qiyməti</th>
              <th className="num">Gəlib</th>
              <th className="num">Qalıb</th>
            </tr>
          </thead>
          <tbody>
            {batches.map((b, i) => (
              <tr key={b.id} className={b.remaining_quantity === 0 ? "muted" : ""}>
                <td>
                  #{b.id} {i === batches.findIndex((x) => x.remaining_quantity > 0) && <span className="badge badge-open">növbəti</span>}
                </td>
                <td>{date(b.received_at)}</td>
                <td>{b.purchase_id ? `#${b.purchase_id}` : "—"}</td>
                <td className="num">{money(b.unit_cost)}</td>
                <td className="num">{b.quantity}</td>
                <td className="num">{b.remaining_quantity}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <form className="row gap writeoff" onSubmit={writeOff}>
        <input type="number" min="1" value={qty} onChange={(e) => setQty(e.target.value)} />
        <button className="btn btn-ghost" disabled={action.busy}>
          Sil (xarab / itki)
        </button>
      </form>
    </div>
  );
}
