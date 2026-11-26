"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { api } from "@/lib/api";

interface AuthMessage {
  message: string;
}

export default function VerifyEmailPage() {
  const started = useRef(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (started.current) return;
    started.current = true;

    let active = true;
    const token = new URLSearchParams(window.location.search).get("token");
    if (!token) {
      const timer = window.setTimeout(() => {
        if (active) setError("This verification link is missing its token.");
      }, 0);
      return () => {
        active = false;
        window.clearTimeout(timer);
      };
    }

    void api<AuthMessage>("/auth/verify-email", {
      method: "POST",
      body: JSON.stringify({ token }),
    })
      .then((result) => {
        if (active) setMessage(result.message);
      })
      .catch((requestError: unknown) => {
        if (active) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Could not verify this email address.",
          );
        }
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-100 px-4 py-12">
      <section className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-sm">
        <p className="text-sm font-semibold text-blue-700">Inventory Copilot</p>
        <h1 className="mt-2 text-2xl font-semibold text-slate-900">
          Email verification
        </h1>
        {!message && !error && (
          <p className="mt-4 text-sm text-slate-600">Verifying your link…</p>
        )}
        {message && (
          <p role="status" className="mt-4 text-sm text-green-800">
            {message}
          </p>
        )}
        {error && (
          <p role="alert" className="mt-4 text-sm text-red-700">
            {error}
          </p>
        )}
        {(message || error) && (
          <Link
            className="mt-6 inline-flex rounded-lg bg-blue-700 px-4 py-2.5 font-medium text-white hover:bg-blue-800"
            href="/login"
          >
            Go to sign in
          </Link>
        )}
      </section>
    </main>
  );
}
