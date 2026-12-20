import { useState } from "react";
import { login, register, setToken } from "../lib/api";
import type { User } from "../types/farm";

interface Props {
  onAuthenticated: (user: User) => void;
}

export function AuthPanel({ onAuthenticated }: Props) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [role, setRole] = useState("manager");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") {
        await register(email, fullName, password, role);
      }
      const res = await login(email, password);
      setToken(res.access_token);
      onAuthenticated(res.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setBusy(false);
    }
  }

  function fillDemoAccount() {
    setMode("login");
    setEmail("manager@farmos.org");
    setPassword("FarmOSDemo2026!");
  }

  return (
    <main className="shell" style={{ maxWidth: 460, marginTop: "3rem" }}>
      <section className="card" aria-labelledby="auth-heading">
        <h1 id="auth-heading" style={{ marginTop: 0 }}>FarmOS Operations</h1>
        <p className="muted">
          Field mapping, crop cycles, input stock, labour and harvest accounting.
        </p>
        {error ? <div role="alert" className="error-banner">{error}</div> : null}
        <form onSubmit={handleSubmit}>
          {mode === "register" ? (
            <div className="form-row">
              <div>
                <label htmlFor="full-name">Full name</label>
                <input
                  id="full-name"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </div>
              <div>
                <label htmlFor="role">Role</label>
                <select id="role" value={role} onChange={(e) => setRole(e.target.value)}>
                  <option value="manager">Manager</option>
                  <option value="agronomist">Agronomist</option>
                  <option value="worker">Worker</option>
                </select>
              </div>
            </div>
          ) : null}
          <div className="form-row">
            <div>
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
            <div>
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
          </div>
          <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
            <button className="btn" type="submit" disabled={busy}>
              {busy ? "Working..." : mode === "login" ? "Sign in" : "Create account"}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setMode(mode === "login" ? "register" : "login")}
            >
              {mode === "login" ? "Need an account?" : "Back to sign in"}
            </button>
            <button type="button" className="btn btn-secondary" onClick={fillDemoAccount}>
              Fill Seed Demo
            </button>
          </div>
        </form>
      </section>
    </main>
  );
}
