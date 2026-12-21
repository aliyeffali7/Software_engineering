import { useState, type FormEvent } from "react";

import { api, type Customer } from "../api";
import { Plus } from "lucide-react";

import { Empty, ErrorBox, FormCard, PageHeader, SearchBox, useAction, useLoad } from "../components/ui";

const EMPTY = { full_name: "", phone: "", car_brand: "", car_model: "", plate: "", note: "" };

export default function CustomersPage() {
  const [q, setQ] = useState("");
  const [customers, error, reload] = useLoad(
    () => api.get<Customer[]>("/customers/", { params: { q: q || undefined } }).then((r) => r.data),
    [q],
  );
  const [form, setForm] = useState(EMPTY);
  const [showForm, setShowForm] = useState(false);
  const action = useAction();

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (await action.run(() => api.post("/customers/", form))) {
      setForm(EMPTY);
      setShowForm(false);
      reload();
    }
  }

  const field = (key: keyof typeof EMPTY, label: string, required = false) => (
    <label>
      {label}
      <input value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} required={required} />
    </label>
  );

  return (
    <>
      <PageHeader
        title="Müştərilər"
        subtitle={customers ? `${customers.length} müştəri` : undefined}
        actions={
          !showForm && (
            <button className="btn btn-primary" onClick={() => setShowForm(true)}>
              <Plus size={16} /> Yeni müştəri
            </button>
          )
        }
      />
      {showForm && (
      <FormCard title="Yeni müştəri" onClose={() => setShowForm(false)} onSubmit={submit} className="form-grid">
        <ErrorBox message={action.error} />
        {field("full_name", "Ad, soyad", true)}
        {field("phone", "Telefon (unikal)", true)}
        {field("car_brand", "Marka")}
        {field("car_model", "Model")}
        {field("plate", "Dövlət nömrəsi")}
        {field("note", "Qeyd")}
        <div className="span-2">
          <button className="btn btn-primary" disabled={action.busy}>
            Əlavə et
          </button>
        </div>
      </FormCard>
      )}

      <div className="toolbar">
        <SearchBox placeholder="Ad, telefon və ya nömrə" value={q} onChange={setQ} />
      </div>
      <ErrorBox message={error} />
      <section className="card card-table">
        {customers?.length === 0 && <Empty>Müştəri tapılmadı.</Empty>}
        {!!customers?.length && (
          <table>
            <thead>
              <tr>
                <th>Ad</th>
                <th>Telefon</th>
                <th>Avtomobil</th>
                <th>Nömrə</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((c) => (
                <tr key={c.id}>
                  <td>{c.full_name}</td>
                  <td>{c.phone}</td>
                  <td>
                    {c.car_brand} {c.car_model}
                  </td>
                  <td>{c.plate && <span className="plate">{c.plate}</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
