import { ThemeToggle } from "@/components/theme-toggle";
import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { ArrowLeft, CircleCheck, HeartPulse } from "lucide-react";
import { Brand } from "@/components/brand";
import { AuthForm } from "@/components/auth-form";

export const metadata: Metadata = { title: "Access your account" };

export default async function Auth({
  searchParams,
}: {
  searchParams: Promise<{ mode?: string; role?: string; next?: string }>;
}) {
  const { mode, role, next } = await searchParams;
  const registration = mode === "register";
  return (
    <main className="auth-shell">
      <section className="auth-main">
        <div className="auth-top">
          <Brand />
          <ThemeToggle />
          <Link href="/" className="back-link">
            <ArrowLeft size={17} /> Home
          </Link>
        </div>
        <div className="auth-content">
          <nav className="tabs" aria-label="Account access">
            <Link
              href="/auth"
              aria-current={!registration ? "page" : undefined}
            >
              Log in
            </Link>
            <Link
              href="/auth?mode=register&role=donor"
              aria-current={registration ? "page" : undefined}
            >
              Register
            </Link>
          </nav>
          <h1>{registration ? "Create your account" : "Welcome back"}</h1>
          <p>
            {registration
              ? "Choose how you’ll use vitaDrop."
              : "Sign in to your vitaDrop account."}
          </p>
          {next?.startsWith("/") && !next.startsWith("//") && (
            <p className="required-note">
              Sign in to continue to your selected workspace.
            </p>
          )}
          <AuthForm
            key={`${mode}:${role}`}
            mode={
              registration
                ? role === "hospital"
                  ? "hospital"
                  : "donor"
                : "login"
            }
          />
        </div>
      </section>
      <aside className="auth-art" aria-label="About vitaDrop">
        <div className="auth-art-inner">
          <Image
            src="/images/auth/auth-blood-drop.webp"
            width={1000}
            height={1000}
            sizes="(max-width: 900px) 0px, 420px"
            alt="Crimson blood drop with a medical cross and stethoscope"
          />
          <span className="eyebrow">
            <HeartPulse size={16} aria-hidden /> vitaDrop Blood Donor Network
          </span>
          <h2>
            Connecting Donors.
            <br />
            Saving Lives.
          </h2>
          <ul>
            <li>
              <CircleCheck size={17} /> Register as a donor
            </li>
            <li>
              <CircleCheck size={17} /> Find compatible matches
            </li>
            <li>
              <CircleCheck size={17} /> Track urgent requests
            </li>
          </ul>
        </div>
      </aside>
    </main>
  );
}
