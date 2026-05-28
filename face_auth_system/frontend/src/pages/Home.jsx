import { ArrowRight, GraduationCap, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";

const universityName = "Нукусский Государственный Технический Университет";

export function Home() {
  return (
    <main className="min-h-screen bg-white text-slate-950">
      <section className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-8">
        <nav className="flex items-center justify-between gap-6 pr-16">
          <div className="flex items-center gap-3">
            <span className="grid h-11 w-11 place-items-center rounded-[8px] bg-blue-600 text-white">
              <GraduationCap />
            </span>
            <span className="max-w-[280px] text-sm font-semibold leading-5 text-slate-900 sm:max-w-none sm:text-lg">
              {universityName}
            </span>
          </div>
          <div className="hidden gap-3 sm:flex">
            <Link className="ghost-button text-slate-700" to="/login">Войти</Link>
            <Link className="secondary-button" to="/register">Регистрация</Link>
          </div>
        </nav>

        <div className="grid flex-1 items-center gap-10 py-16 lg:grid-cols-[1fr_0.8fr]">
          <div className="max-w-4xl">
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-blue-100 bg-blue-50 px-4 py-2 text-sm font-medium text-blue-700">
              <ShieldCheck size={16} />
              Безопасный вход в университетский портал
            </div>
            <h1 className="text-4xl font-bold leading-tight text-slate-950 sm:text-6xl">{universityName}</h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600">
              Минималистичная локальная платформа для регистрации, входа через Face ID в реальном времени
              и работы с личными кабинетами студентов, преподавателей и администратора.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link className="primary-button" to="/login">
                Войти через Face ID
                <ArrowRight size={18} />
              </Link>
              <Link className="secondary-button" to="/register">Создать профиль</Link>
            </div>
          </div>

          <div className="rounded-[8px] border border-blue-100 bg-blue-50 p-6">
            <div className="grid gap-4">
              {[
                ["Администратор", "Активность сайта, время входов, логи, студенты и преподаватели."],
                ["Преподаватель", "Группы, предметы и журнал студентов."],
                ["Студент", "Предметы, посещаемость и личный кабинет."]
              ].map(([title, text]) => (
                <div key={title} className="rounded-[8px] border border-blue-100 bg-white p-5">
                  <h2 className="font-semibold text-blue-700">{title}</h2>
                  <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
