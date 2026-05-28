import { Activity, BookOpen, CalendarCheck, LogOut, ShieldCheck, Users, Wifi, WifiOff } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { api } from "../lib/api.js";
import { useAuth } from "../state/AuthContext.jsx";

export function Dashboard() {
  const { user, logout } = useAuth();
  const [stats, setStats] = useState(null);
  const [students, setStudents] = useState([]);
  const [adminSummary, setAdminSummary] = useState(null);

  useEffect(() => {
    async function load() {
      if (user?.role === "admin") {
        const { data } = await api.get("/admin/summary");
        setAdminSummary(data);
        return;
      }

      const { data: dashboard } = await api.get("/dashboard/stats");
      setStats(dashboard);
      if (user?.role === "teacher") {
        const { data } = await api.get("/students");
        setStudents(data);
      }
    }
    load();
  }, [user?.role]);

  return (
    <main className="mx-auto min-h-screen max-w-7xl bg-white px-6 py-10 text-slate-950">
      <header className="flex flex-col justify-between gap-5 border-b border-blue-100 pb-8 pr-16 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-blue-700">{user?.role}</p>
          <h1 className="mt-2 text-4xl font-bold">{user?.fullname}</h1>
          <p className="mt-2 text-slate-500">{user?.university_id} · {user?.email}</p>
        </div>
        <button type="button" onClick={logout} className="secondary-button">
          <LogOut size={18} />
          Выйти
        </button>
      </header>

      {user?.role === "admin" ? (
        <AdminPanel summary={adminSummary} />
      ) : (
        <>
          <section className="mt-8 grid gap-4 md:grid-cols-3">
            <Metric icon={<CalendarCheck />} title="Посещаемость" value={`${stats?.attendance ?? 0}%`} />
            <Metric icon={<BookOpen />} title="Предметы" value={stats?.subjects?.length ?? 0} />
            <Metric icon={<Users />} title={user?.role === "teacher" ? "Группы" : "Группа"} value={user?.role === "teacher" ? stats?.groups?.length ?? 0 : "CS-21-01"} />
          </section>

          {user?.role === "student" ? <StudentPanel stats={stats} /> : <TeacherPanel stats={stats} students={students} />}
        </>
      )}
    </main>
  );
}

function Metric({ icon, title, value }) {
  return (
    <div className="rounded-[8px] border border-blue-100 bg-white p-5 shadow-sm">
      <div className="mb-4 text-blue-700">{icon}</div>
      <p className="text-sm text-slate-500">{title}</p>
      <p className="mt-2 text-3xl font-bold text-slate-950">{value}</p>
    </div>
  );
}

function AdminPanel({ summary }) {
  const students = useMemo(() => (summary?.users || []).filter((item) => item.role === "student"), [summary]);
  const teachers = useMemo(() => (summary?.users || []).filter((item) => item.role === "teacher"), [summary]);

  return (
    <>
      <section className="mt-8 grid gap-4 md:grid-cols-4">
        <Metric icon={<Users />} title="Всего пользователей" value={summary?.total_users ?? 0} />
        <Metric icon={<Wifi />} title="Онлайн" value={summary?.online_users ?? 0} />
        <Metric icon={<WifiOff />} title="Оффлайн" value={summary?.offline_users ?? 0} />
        <Metric icon={<ShieldCheck />} title="Администраторы" value={summary?.admins ?? 0} />
      </section>

      <section className="mt-8 grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
        <div className="grid gap-6">
          <PeopleList title="Студенты на сайте" items={students} />
          <PeopleList title="Преподаватели на сайте" items={teachers} />
        </div>

        <div className="panel">
          <div className="flex items-center gap-3">
            <Activity className="text-blue-700" size={20} />
            <h2 className="panel-title">Активность, время входов и изменения</h2>
          </div>
          <div className="mt-4 max-h-[660px] overflow-auto rounded-[8px] border border-blue-100">
            {(summary?.recent_logs || []).map((log) => (
              <div key={log.id} className="border-b border-blue-100 p-4 last:border-0">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-medium text-slate-950">{humanAction(log.action)}</p>
                  <time className="text-xs text-slate-500">{formatDate(log.created_at)}</time>
                </div>
                <p className="mt-2 text-sm text-slate-600">{log.detail}</p>
                {log.ip_address && <p className="mt-1 text-xs text-slate-500">IP: {log.ip_address}</p>}
              </div>
            ))}
          </div>
        </div>
      </section>
    </>
  );
}

function PeopleList({ title, items }) {
  return (
    <div className="panel">
      <h2 className="panel-title">{title}</h2>
      <div className="mt-4 overflow-hidden rounded-[8px] border border-blue-100">
        {items.length === 0 ? (
          <p className="p-4 text-sm text-slate-500">Пока нет данных</p>
        ) : (
          items.map((item) => (
            <div key={item.id} className="grid gap-2 border-b border-blue-100 p-4 last:border-0 sm:grid-cols-[1fr_auto]">
              <div>
                <p className="font-medium text-slate-950">{item.fullname}</p>
                <p className="text-sm text-slate-500">{item.email}</p>
              </div>
              <div className="text-left sm:text-right">
                <p className="text-sm font-semibold text-blue-700">{item.university_id}</p>
                <p className="text-xs text-slate-500">Последняя активность: {formatDate(item.last_seen_at) || "нет"}</p>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

function StudentPanel({ stats }) {
  return (
    <section className="mt-8 grid gap-6 lg:grid-cols-[1fr_0.8fr]">
      <div className="panel">
        <h2 className="panel-title">Предметы</h2>
        <div className="mt-4 grid gap-3">
          {(stats?.subjects || []).map((subject) => (
            <div key={subject} className="flex items-center justify-between rounded-[8px] bg-blue-50 p-4">
              <span>{subject}</span>
              <span className="text-sm text-blue-700">active</span>
            </div>
          ))}
        </div>
      </div>
      <div className="panel">
        <h2 className="panel-title">Посещаемость</h2>
        <div className="mt-6 h-4 overflow-hidden rounded-full bg-blue-100">
          <div className="h-full bg-blue-600" style={{ width: `${stats?.attendance || 0}%` }} />
        </div>
      </div>
    </section>
  );
}

function TeacherPanel({ stats, students }) {
  return (
    <section className="mt-8 grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
      <div className="panel">
        <h2 className="panel-title">Группы</h2>
        <div className="mt-4 grid gap-3">
          {(stats?.groups || []).map((group) => (
            <div key={group} className="rounded-[8px] bg-blue-50 p-4">{group}</div>
          ))}
        </div>
      </div>
      <div className="panel">
        <h2 className="panel-title">Журнал студентов</h2>
        <div className="mt-4 overflow-hidden rounded-[8px] border border-blue-100">
          {students.map((student) => (
            <div key={student.id} className="grid grid-cols-[1fr_auto] gap-4 border-b border-blue-100 p-4 last:border-0">
              <span>{student.fullname}</span>
              <span className="text-sm text-slate-500">{student.university_id}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function humanAction(action) {
  const names = {
    login_success: "Вход выполнен",
    login_failed: "Ошибка входа",
    face_login_success: "Face ID вход выполнен",
    face_login_failed: "Ошибка Face ID",
    user_registered: "Регистрация пользователя",
    http_request: "Запрос к сайту"
  };
  return names[action] || action;
}

function formatDate(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat("ru-RU", {
    dateStyle: "short",
    timeStyle: "medium"
  }).format(new Date(value));
}
