import { useEffect, useState } from "react";
import { api } from "../api/client";

const ROLES = [
  {
    id: "student",
    label: "Student",
    accent: "#10b981",
    badge: "Student Portal",
    heading: "Track your study abroad journey",
    subtitle: "Check applications, upload documents, and message your counselor.",
    placeholder: "student@example.com",
  },
  {
    id: "admin",
    label: "Admin",
    accent: "#6366f1",
    badge: "Counselor & Staff",
    heading: "Manage leads & applications",
    subtitle: "Review student documents, assign tasks, and move deals forward.",
    placeholder: "admin@consultancy.com",
  },
  {
    id: "owner",
    label: "Founder",
    accent: "#f59e0b",
    badge: "Executive Control",
    heading: "Full consultancy overview",
    subtitle: "Monitor pipeline health, team performance, and system status.",
    placeholder: "founder@consultancy.com",
  },
];

export default function LoginPage({ onLogin }) {
  const [role, setRole] = useState("student");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPass, setShowPass] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState({ api: "checking", db: "checking" });

  const current = ROLES.find((r) => r.id === role);

  useEffect(() => {
    let active = true;
    Promise.allSettled([api.health(), api.dbHealth()]).then(([h, d]) => {
      if (!active) return;
      setStatus({
        api: h.status === "fulfilled" ? "ok" : "error",
        db: d.status === "fulfilled" ? "reachable" : "unreachable",
      });
    });
    return () => {
      active = false;
    };
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    if (!email.trim() || !password.trim()) {
      setError("Enter both email and password.");
      return;
    }

    try {
      setLoading(true);
      const data = await api.login(email.trim(), password, role);
      if (data?.access_token) {
        localStorage.setItem("eco_token", data.access_token);
      }
      const user = {
        email: email.trim(),
        role: data?.user?.role || role,
        name: data?.user?.name || email.split("@")[0],
      };
      localStorage.setItem("eco_user", JSON.stringify(user));
      onLogin(user);
    } catch (err) {
      setError(err.message || "Login failed. Check your credentials.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div
          style={{
            ...styles.left,
            background: `radial-gradient(circle at top left, ${current.accent}26, transparent 55%), #0b0f17`,
          }}
        >
          <div>
            <div style={styles.brandRow}>
              <div style={{ ...styles.logoDot, background: current.accent }} />
              <span style={styles.brandName}>Education Consultancy OS</span>
            </div>
            <span
              style={{
                ...styles.badge,
                color: current.accent,
                borderColor: `${current.accent}44`,
                background: `${current.accent}14`,
              }}
            >
              {current.badge}
            </span>
            <h1 style={styles.leftTitle}>{current.heading}</h1>
            <p style={styles.leftSub}>{current.subtitle}</p>
          </div>

          <div style={styles.statusPill}>
            <span
              style={{
                ...styles.statusDot,
                background:
                  status.api === "ok" && status.db === "reachable"
                    ? "#10b981"
                    : status.api === "checking"
                    ? "#f59e0b"
                    : "#ef4444",
              }}
            />
            <span>
              API: <strong>{status.api}</strong> &nbsp;|&nbsp; DB:{" "}
              <strong>{status.db}</strong>
            </span>
          </div>
        </div>

        <div style={styles.right}>
          <div style={styles.roleTabs}>
            {ROLES.map((r) => {
              const active = r.id === role;
              return (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => {
                    setRole(r.id);
                    setError("");
                  }}
                  style={{
                    ...styles.roleTab,
                    background: active ? `${r.accent}22` : "transparent",
                    color: active ? "#f8fafc" : "#94a3b8",
                    borderColor: active ? `${r.accent}66` : "transparent",
                  }}
                >
                  {r.label}
                </button>
              );
            })}
          </div>

          <h2 style={styles.formTitle}>Sign in as {current.label}</h2>
          <p style={styles.formSub}>Enter your credentials to continue.</p>

          <form onSubmit={handleSubmit} style={styles.form}>
            <label style={styles.label}>
              Email address
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder={current.placeholder}
                style={styles.input}
                autoComplete="email"
              />
            </label>

            <label style={styles.label}>
              Password
              <div style={styles.passWrap}>
                <input
                  type={showPass ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  style={{ ...styles.input, paddingRight: 64, marginTop: 0 }}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  onClick={() => setShowPass((v) => !v)}
                  style={styles.showBtn}
                >
                  {showPass ? "Hide" : "Show"}
                </button>
              </div>
            </label>

            {error && <div style={styles.errorBox}>{error}</div>}

            <button
              type="submit"
              disabled={loading}
              style={{
                ...styles.submitBtn,
                background: current.accent,
                opacity: loading ? 0.7 : 1,
              }}
            >
              {loading ? "Signing in..." : `Continue as ${current.label}`}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    background: "#070a10",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    padding: 20,
    fontFamily: "Inter, system-ui, -apple-system, sans-serif",
    color: "#f8fafc",
  },
  card: {
    width: "100%",
    maxWidth: 920,
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
    borderRadius: 20,
    overflow: "hidden",
    border: "1px solid #1e293b",
    background: "#0f172a",
    boxShadow: "0 24px 60px rgba(0,0,0,0.5)",
  },
  left: {
    padding: 36,
    display: "flex",
    flexDirection: "column",
    justifyContent: "space-between",
    borderRight: "1px solid #1e293b",
    gap: 32,
  },
  brandRow: { display: "flex", alignItems: "center", gap: 10, marginBottom: 28 },
  logoDot: { width: 12, height: 12, borderRadius: "50%" },
  brandName: { fontSize: 16, fontWeight: 700, letterSpacing: "-0.02em" },
  badge: {
    display: "inline-block",
    fontSize: 12,
    fontWeight: 600,
    padding: "4px 10px",
    borderRadius: 999,
    border: "1px solid",
    marginBottom: 14,
  },
  leftTitle: { fontSize: 28, lineHeight: 1.2, margin: "0 0 12px", fontWeight: 700 },
  leftSub: { color: "#94a3b8", fontSize: 14, lineHeight: 1.6, margin: 0 },
  statusPill: {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    fontSize: 12,
    color: "#cbd5e1",
    background: "#111827",
    border: "1px solid #1e293b",
    padding: "8px 12px",
    borderRadius: 999,
    width: "fit-content",
  },
  statusDot: { width: 8, height: 8, borderRadius: "50%" },
  right: { padding: 36, display: "flex", flexDirection: "column", justifyContent: "center" },
  roleTabs: {
    display: "grid",
    gridTemplateColumns: "repeat(3, 1fr)",
    gap: 6,
    background: "#0b0f17",
    padding: 5,
    borderRadius: 12,
    border: "1px solid #1e293b",
    marginBottom: 28,
  },
  roleTab: {
    padding: "9px 10px",
    borderRadius: 8,
    border: "1px solid transparent",
    fontSize: 13,
    fontWeight: 600,
    cursor: "pointer",
    transition: "0.15s ease",
  },
  formTitle: { fontSize: 22, margin: "0 0 6px", fontWeight: 700 },
  formSub: { color: "#94a3b8", fontSize: 13, margin: "0 0 24px" },
  form: { display: "flex", flexDirection: "column", gap: 16 },
  label: { display: "flex", flexDirection: "column", gap: 6, fontSize: 13, color: "#cbd5e1" },
  input: {
    width: "100%",
    boxSizing: "border-box",
    padding: "11px 13px",
    borderRadius: 10,
    border: "1px solid #334155",
    background: "#0b0f17",
    color: "#f8fafc",
    fontSize: 14,
    outline: "none",
  },
  passWrap: { position: "relative", display: "flex", alignItems: "center" },
  showBtn: {
    position: "absolute",
    right: 10,
    background: "transparent",
    border: "none",
    color: "#94a3b8",
    fontSize: 12,
    cursor: "pointer",
    fontWeight: 600,
  },
  errorBox: {
    background: "#450a0a",
    border: "1px solid #7f1d1d",
    color: "#fecaca",
    padding: "10px 12px",
    borderRadius: 10,
    fontSize: 13,
  },
  submitBtn: {
    marginTop: 6,
    padding: "12px 16px",
    borderRadius: 10,
    border: "none",
    color: "#0b0f17",
    fontWeight: 700,
    fontSize: 14,
    cursor: "pointer",
  },
};
