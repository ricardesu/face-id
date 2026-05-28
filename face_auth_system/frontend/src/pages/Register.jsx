import { ArrowLeft, Camera, Loader2 } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { WebcamModal } from "../components/WebcamModal.jsx";
import { api } from "../lib/api.js";
import { useAuth } from "../state/AuthContext.jsx";

const initialForm = {
  fullname: "",
  university_id: "",
  email: "",
  password: "",
  role: "student"
};

export function Register() {
  const [form, setForm] = useState(initialForm);
  const [modalOpen, setModalOpen] = useState(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const { setSession } = useAuth();
  const navigate = useNavigate();

  function updateField(event) {
    setForm((value) => ({ ...value, [event.target.name]: event.target.value }));
  }

  async function submitWithFace(faceImage) {
    setSaving(true);
    setError("");
    try {
      const { data } = await api.post("/register", { ...form, face_image: faceImage });
      setSession(data.access_token, data.user);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось зарегистрировать пользователя");
    } finally {
      setSaving(false);
      setModalOpen(false);
    }
  }

  return (
    <main className="mx-auto grid min-h-screen max-w-6xl items-center gap-10 bg-white px-6 py-16 lg:grid-cols-[0.9fr_1.1fr]">
      <section>
        <Link to="/" className="mb-8 inline-flex items-center gap-2 text-sm text-slate-500 hover:text-blue-700">
          <ArrowLeft size={16} />
          На главную
        </Link>
        <h1 className="text-4xl font-bold text-slate-950">Регистрация пользователя</h1>
        <p className="mt-4 text-slate-600">
          Заполните профиль, затем система сделает снимок лица и сохранит локальный embedding в базе.
        </p>
      </section>

      <section className="rounded-[8px] border border-blue-100 bg-white p-6 shadow-sm">
        <div className="grid gap-4">
          <input className="input" name="fullname" placeholder="ФИО" value={form.fullname} onChange={updateField} />
          <input className="input" name="university_id" placeholder="ID студента/преподавателя" value={form.university_id} onChange={updateField} />
          <input className="input" name="email" type="email" placeholder="Email" value={form.email} onChange={updateField} />
          <input className="input" name="password" type="password" placeholder="Пароль, минимум 8 символов" value={form.password} onChange={updateField} />
          <select className="input" name="role" value={form.role} onChange={updateField}>
            <option value="student">student</option>
            <option value="teacher">teacher</option>
          </select>
        </div>
        {error && <p className="mt-4 rounded-[8px] bg-rose-500/10 p-3 text-sm text-rose-600">{error}</p>}
        <button type="button" onClick={() => setModalOpen(true)} disabled={saving} className="primary-button mt-6 w-full justify-center">
          {saving ? <Loader2 className="animate-spin" size={18} /> : <Camera size={18} />}
          Сохранить Face ID
        </button>
      </section>

      <WebcamModal open={modalOpen} mode="register" onClose={() => setModalOpen(false)} onCapture={submitWithFace} />
    </main>
  );
}
