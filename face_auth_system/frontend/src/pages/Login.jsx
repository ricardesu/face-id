import { ArrowLeft, KeyRound, ScanFace } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { WebcamModal } from "../components/WebcamModal.jsx";
import { api } from "../lib/api.js";
import { useAuth } from "../state/AuthContext.jsx";

export function Login() {
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const { setSession } = useAuth();
  const navigate = useNavigate();

  async function probe(frame) {
    const { data } = await api.post("/face-login", { frame });
    if (data.authenticated) {
      setSession(data.access_token, data.user);
      setModalOpen(false);
      navigate("/dashboard");
    }
    return data;
  }

  async function passwordLogin(event) {
    event.preventDefault();
    setError("");
    try {
      const { data } = await api.post("/login", form);
      setSession(data.access_token, data.user);
      navigate("/dashboard");
    } catch {
      setError("Неверный email или пароль");
    }
  }

  return (
    <main className="mx-auto grid min-h-screen max-w-6xl items-center gap-10 bg-white px-6 py-16 lg:grid-cols-[1fr_0.9fr]">
      <section>
        <Link to="/" className="mb-8 inline-flex items-center gap-2 text-sm text-slate-500 hover:text-blue-700">
          <ArrowLeft size={16} />
          На главную
        </Link>
        <h1 className="text-4xl font-bold text-slate-950">Вход в личный кабинет</h1>
        <p className="mt-4 max-w-xl text-slate-600">
          Используйте Face ID в реальном времени или войдите по паролю. Администратор получает доступ к панели активности сайта.
        </p>
        <button type="button" onClick={() => setModalOpen(true)} className="primary-button mt-8">
          <ScanFace size={18} />
          Войти через Face ID
        </button>
      </section>

      <form onSubmit={passwordLogin} className="rounded-[8px] border border-blue-100 bg-white p-6 shadow-sm">
        <div className="mb-5 flex items-center gap-3">
          <span className="grid h-10 w-10 place-items-center rounded-[8px] bg-blue-600 text-white">
            <KeyRound size={18} />
          </span>
          <div>
            <h2 className="font-semibold text-slate-950">Вход по паролю</h2>
            <p className="text-sm text-slate-500">admin@university.local / Admin123!</p>
          </div>
        </div>
        <div className="grid gap-4">
          <input className="input" type="email" placeholder="Email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} />
          <input className="input" type="password" placeholder="Пароль" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} />
        </div>
        {error && <p className="mt-4 rounded-[8px] bg-rose-500/10 p-3 text-sm text-rose-600">{error}</p>}
        <button className="secondary-button mt-6 w-full justify-center" type="submit">Войти по паролю</button>
      </form>

      <WebcamModal open={modalOpen} mode="login" onClose={() => setModalOpen(false)} onProbe={probe} />
    </main>
  );
}
