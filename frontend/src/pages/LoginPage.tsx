import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";

import { errorMessage } from "../api";
import { useAuth } from "../auth";
import { ErrorBox } from "../components/ui";

export default function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(email.trim(), password);
      navigate("/");
    } catch (err) {
      const msg = errorMessage(err);
      setError(msg.includes("401") || msg.includes("No active") ? "E-poçt və ya şifrə yanlışdır." : msg);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-page">
      <form className="card login-card" onSubmit={submit}>
        <div className="brand brand-lg">
          <img src="/favicon.svg" alt="" width={40} height={40} />
          <span>
            Servo <b>Lite</b>
          </span>
        </div>
        <p className="muted">Avtoservis idarəetmə sistemi</p>
        <ErrorBox message={error} />
        <label>
          E-poçt
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus />
        </label>
        <label>
          Şifrə
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        <button className="btn btn-primary" disabled={busy}>
          {busy ? "Gözləyin…" : "Daxil ol"}
        </button>
        <p className="hint">
          Demo: <code>admin@servo.az / admin12345</code> və ya <code>rashad@servo.az / usta12345</code>
        </p>
      </form>
    </div>
  );
}
