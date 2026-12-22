import { Search, X, type LucideIcon } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { Link } from "react-router-dom";

import { errorMessage } from "../api";

export function ErrorBox({ message }: { message: string | null }) {
  if (!message) return null;
  return (
    <div className="alert alert-error" role="alert">
      {message}
    </div>
  );
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: ReactNode }) {
  return (
    <header className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="muted">{subtitle}</p>}
      </div>
      {actions && <div className="row gap">{actions}</div>}
    </header>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="empty">{children}</div>;
}

export type Tone = "blue" | "green" | "amber" | "red" | "slate";

/** A headline number with an icon. `to` makes the whole tile a link. */
export function Kpi({
  label,
  value,
  icon: Icon,
  tone = "blue",
  hint,
  to,
  alert,
}: {
  label: string;
  value: string;
  icon: LucideIcon;
  tone?: Tone;
  hint?: string;
  to?: string;
  alert?: boolean;
}) {
  const body = (
    <>
      <span className={`kpi-icon tone-${tone}`} aria-hidden>
        <Icon size={18} strokeWidth={2.2} />
      </span>
      <span className="kpi-text">
        <span className="kpi-label">{label}</span>
        <strong className={`kpi-value ${alert ? "danger" : ""}`}>{value}</strong>
        {hint && <span className="kpi-hint">{hint}</span>}
      </span>
    </>
  );
  return to ? (
    <Link to={to} className="kpi kpi-link">
      {body}
    </Link>
  ) : (
    <div className="kpi">{body}</div>
  );
}

/** A card holding a create form, opened from the page header. */
export function FormCard({
  title,
  onClose,
  onSubmit,
  children,
  className = "",
}: {
  title: string;
  onClose: () => void;
  onSubmit: (e: FormEvent) => void;
  children: ReactNode;
  className?: string;
}) {
  return (
    <form className={`card form-card ${className}`} onSubmit={onSubmit}>
      <div className="card-head">
        <h2>{title}</h2>
        <button type="button" className="icon-btn" onClick={onClose} aria-label="Bağla">
          <X size={18} />
        </button>
      </div>
      {children}
    </form>
  );
}

export function SearchBox({
  value,
  onChange,
  placeholder,
}: {
  value: string;
  onChange: (v: string) => void;
  placeholder: string;
}) {
  return (
    <label className="search">
      <Search size={16} aria-hidden />
      <input value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} aria-label={placeholder} />
    </label>
  );
}

/** Load data once and reload on demand. Returns [data, error, reload].
 *  Only the newest request may set state, so a slow old search never replaces a newer one. */
export function useLoad<T>(loader: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  const latest = useRef(0);

  const reload = useCallback(() => {
    const request = ++latest.current;
    loader()
      .then((value) => {
        if (request !== latest.current) return;
        setData(value);
        setError(null);
      })
      .catch((err) => {
        if (request === latest.current) setError(errorMessage(err));
      });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    reload();
  }, [reload]);

  return [data, error, reload] as const;
}

export function Pager({ page, pageSize, total, onChange }: { page: number; pageSize: number; total: number; onChange: (page: number) => void }) {
  if (total <= pageSize) return null;
  const pages = Math.ceil(total / pageSize);
  return (
    <nav className="pager" aria-label="Səhifələr">
      <button type="button" className="btn btn-sm" disabled={page <= 1} onClick={() => onChange(page - 1)}>
        ← Əvvəlki
      </button>
      <span className="muted">
        Səhifə {page} / {pages}
      </span>
      <button type="button" className="btn btn-sm" disabled={page >= pages} onClick={() => onChange(page + 1)}>
        Növbəti →
      </button>
    </nav>
  );
}

/** Run an action, keep its error, and tell the caller if it worked. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const run = useCallback(async (action: () => Promise<unknown>) => {
    setBusy(true);
    setError(null);
    try {
      await action();
      return true;
    } catch (err) {
      setError(errorMessage(err));
      return false;
    } finally {
      setBusy(false);
    }
  }, []);

  return { busy, error, setError, run };
}
