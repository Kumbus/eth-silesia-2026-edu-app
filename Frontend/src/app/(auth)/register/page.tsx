"use client";

import { type CredentialResponse, GoogleLogin } from "@react-oauth/google";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { useUserStore } from "@/store/useUserStore";

type GoogleAccountsWindow = Window & {
  google?: {
    accounts?: {
      id?: {
        cancel?: () => void;
      };
    };
  };
};

export default function RegisterPage() {
  const router = useRouter();
  const login = useUserStore((state) => state.login);
  const [isLoading, setIsLoading] = useState(false);
  const [showGoogle, setShowGoogle] = useState(false);
  const [agreedToTerms, setAgreedToTerms] = useState(false);

  // Delay rendering GoogleLogin to avoid FedCM "Only one navigator.credentials.get request may be outstanding" error
  useEffect(() => {
    // Aggressively clear any possible hanging requests from browser's FedCM
    try {
      const googleWindow = window as GoogleAccountsWindow;
      googleWindow.google?.accounts?.id?.cancel?.();
    } catch (_e) {}

    const timer = setTimeout(() => {
      setShowGoogle(true);
    }, 1000);
    return () => clearTimeout(timer);
  }, []);

  const handleGoogleSuccess = async (
    credentialResponse: CredentialResponse,
  ) => {
    if (!agreedToTerms) return;
    try {
      setIsLoading(true);
      const res = await fetch("http://localhost:8000/api/auth/google/token", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id_token: credentialResponse.credential }),
      });

      if (!res.ok) {
        throw new Error("Registration failed");
      }

      const data = await res.json();

      let username = "Player";
      let xp = 0;
      let level = 1;
      let avatarUrl: string | null = null;
      try {
        const userRes = await fetch("http://localhost:8000/api/users/me", {
          headers: { Authorization: `Bearer ${data.access_token}` },
        });
        if (userRes.ok) {
          const userData = await userRes.json();
          if (userData.full_name || userData.username) {
            username = userData.full_name || userData.username;
          }
          if (userData.xp) {
            xp = userData.xp;
          }
          if (userData.level) {
            level = userData.level;
          }
          if (userData.avatar_url) {
            avatarUrl = userData.avatar_url;
          }
        }
      } catch (e) {
        console.error("Failed to fetch user profile", e);
      }

      login(
        username,
        data.access_token,
        data.refresh_token,
        xp,
        level,
        avatarUrl,
      );
      router.push("/map");
    } catch (error) {
      console.error("Google register error: ", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen w-full flex items-center justify-center overflow-hidden">
      <div
        className="absolute inset-0 bg-cover bg-center scale-110 blur-xl brightness-50"
        style={{ backgroundImage: "url('/images/map.jpg')" }}
      />

      <main className="relative z-10 w-full max-w-md p-4">
        <div className="bg-white/80 backdrop-blur-md rounded-3xl shadow-2xl border border-white/20 p-8 md:p-12 text-center">
          <div className="mb-8">
            <h1 className="text-3xl font-black text-slate-800 tracking-tight mb-2">
              Create an Account
            </h1>
            <p className="text-slate-500 font-medium">
              Join the adventure in the knowledge mine.
            </p>
          </div>

          <div className="space-y-6">
            {/* RODO CHECKBOX */}
            <div className="flex items-start gap-3 bg-slate-50/50 p-4 rounded-xl border border-slate-200 text-left mb-2">
              <input
                id="rodo"
                type="checkbox"
                checked={agreedToTerms}
                onChange={(e) => setAgreedToTerms(e.target.checked)}
                className="mt-1 w-4 h-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500 cursor-pointer"
              />
              <label
                htmlFor="rodo"
                className="text-xs text-slate-600 font-medium cursor-pointer leading-relaxed"
              >
                I accept the{" "}
                <Link
                  href="/privacy-policy"
                  className="text-blue-600 font-bold hover:underline"
                >
                  Terms and Privacy Policy
                </Link>{" "}
                and consent to the processing of my personal data (GDPR).
              </label>
            </div>

            <div className="w-full flex flex-col items-center justify-center min-h-[40px]">
              {!isLoading && showGoogle ? (
                <div
                  className={`transition-all duration-300 flex flex-col items-center ${agreedToTerms ? "opacity-100" : "opacity-40 grayscale pointer-events-none"}`}
                >
                  <GoogleLogin
                    onSuccess={handleGoogleSuccess}
                    onError={() => console.log("Google login error")}
                    auto_select={false}
                  />
                  {!agreedToTerms && (
                    <p className="text-[10px] text-red-500 font-black uppercase tracking-widest mt-3">
                      Accept the terms
                    </p>
                  )}
                </div>
              ) : (
                isLoading && (
                  <div className="text-slate-400 font-bold text-sm animate-pulse">
                    Registering...
                  </div>
                )
              )}
            </div>
          </div>

          <div className="mt-8 pt-6 border-t border-slate-200">
            <p className="text-sm text-slate-500 font-medium">
              Already have an account?{" "}
              <Link
                href="/login"
                className="text-blue-600 font-bold hover:underline"
              >
                Log in
              </Link>
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
