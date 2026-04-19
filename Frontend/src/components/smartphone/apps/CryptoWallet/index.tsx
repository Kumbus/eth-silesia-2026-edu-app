"use client";

import Cookies from "js-cookie";
import {
  ArrowDownToLine,
  ArrowRightLeft,
  ChevronLeft,
  Clipboard,
  Send,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import NumberDisplay from "@/components/ui/NumberDisplay";
import TransactionSuccess from "@/components/ui/TransactionSuccess";
import { useBalances } from "@/hooks/useBalances";
import { useCoinList } from "@/hooks/useCoinList";
import { useSmartphoneStore } from "@/store/useSmartphoneStore";

export default function WalletApp() {
  const [view, setView] = useState<"home" | "send" | "success-transfer">(
    "home",
  );
  const [addressInput, setAddressInput] = useState("");
  const [lastTxAmount, setLastTxAmount] = useState("0");

  const { balances } = useBalances();
  const { coins } = useCoinList();
  const { completeTask, scenarioId } = useSmartphoneStore();

  const SEND_AMOUNT = 0.01;

  // Current scenario order (null = unknown/loading)
  const [scenarioOrder, setScenarioOrder] = useState<number | null>(null);

  // Onboarding state for Scenario 1
  const [onboardingStep, setOnboardingStep] = useState<
    "idle" | "seed" | "verify" | "finished"
  >("idle");
  const [generatedSeed, setGeneratedSeed] = useState<string[]>([]);
  const [userInput, setUserInput] = useState<string[]>(Array(6).fill(""));
  const [onboardingError, setOnboardingError] = useState<string | null>(null);

  const WORD_POOL = [
    "apple",
    "banana",
    "cherry",
    "dragon",
    "eagle",
    "forest",
    "ghost",
    "honey",
    "island",
    "jungle",
    "kite",
    "lemon",
    "mountain",
    "night",
    "ocean",
    "planet",
    "queen",
    "river",
    "stone",
    "tiger",
    "universe",
    "valley",
    "winter",
    "xenon",
    "yellow",
    "zebra",
    "anchor",
    "bridge",
    "castle",
    "desert",
    "energy",
    "flower",
    "garden",
    "harbor",
    "icicle",
    "jacket",
    "knight",
    "lantern",
    "meteor",
    "nebula",
  ];
  // Identify ETH data
  const ethCoin = useMemo(() => coins.find((c) => c.symbol === "ETH"), [coins]);
  const ethBalance = useMemo(() => {
    if (!ethCoin) return 0;
    return balances[ethCoin.id] || 0;
  }, [balances, ethCoin]);

  const ethUsdValue = useMemo(() => {
    if (!ethCoin) return 0;
    return ethBalance * Number(ethCoin.price || 0);
  }, [ethBalance, ethCoin]);

  // Fetch scenario order to know which validation mode to use
  useEffect(() => {
    if (!scenarioId) return;
    const fetchOrder = async () => {
      try {
        const token = Cookies.get("access_token");
        const res = await fetch(
          `http://localhost:8000/api/scenarios/${scenarioId}`,
          {
            headers: token ? { Authorization: `Bearer ${token}` } : undefined,
          },
        );
        if (res.ok) {
          const data = await res.json();
          if (data.order !== undefined) {
            setScenarioOrder(data.order);
          }
        }
      } catch (e) {
        console.error("Error fetching scenario:", e);
      }
    };
    fetchOrder();
  }, [scenarioId]);

  // --- MODULE 1: Wallet creation (Onboarding) ---
  const startOnboarding = () => {
    const shuffled = [...WORD_POOL].sort(() => 0.5 - Math.random());
    const seed = shuffled.slice(0, 6);
    setGeneratedSeed(seed);
    setOnboardingStep("seed");
    setOnboardingError(null);
  };

  const handleVerifyWallet = () => {
    const isValid = userInput.every(
      (word, index) =>
        word.toLowerCase().trim() === generatedSeed[index].toLowerCase(),
    );
    if (isValid) {
      setOnboardingStep("finished");
      completeTask();
    } else {
      setOnboardingError("Incorrect words. Try again.");
    }
  };

  // --- MODULE 2: transfer using the clipboard address ---
  const handlePasteFromClipboard = async () => {
    try {
      const text = await navigator.clipboard.readText();
      setAddressInput(text);
    } catch (e) {
      console.error("No clipboard access:", e);
    }
  };

  const handleSend = () => {
    if (addressInput.length > 5 && ethBalance >= SEND_AMOUNT) {
      setLastTxAmount(SEND_AMOUNT.toString());
      setView("success-transfer");
      completeTask();
    }
  };

  return (
    <div className="flex-1 bg-white w-full h-full flex flex-col pt-8 text-slate-800 relative font-sans overflow-hidden">
      {/* HEADER */}
      <div className="px-4 py-2 flex items-center bg-white min-h-12">
        {view === "send" ||
        (scenarioOrder === 1 &&
          onboardingStep !== "idle" &&
          onboardingStep !== "finished") ? (
          <button
            type="button"
            onClick={() => {
              if (view === "send") setView("home");
              else if (onboardingStep === "seed") setOnboardingStep("idle");
              else if (onboardingStep === "verify") setOnboardingStep("seed");
            }}
            className="text-blue-500 font-bold p-1 cursor-pointer"
          >
            <ChevronLeft size={24} />
          </button>
        ) : (
          <div className="h-8"></div>
        )}
      </div>

      {/* ONBOARDING (Scenario 1) */}
      {scenarioOrder === 1 && onboardingStep !== "finished" && (
        <div className="flex-1 flex flex-col p-6 animate-in fade-in slide-in-from-bottom-4 duration-500 bg-white">
          {onboardingStep === "idle" && (
            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-8">
              <div className="w-24 h-24 bg-blue-100 rounded-3xl flex items-center justify-center text-blue-600 transform rotate-12 shadow-lg">
                <Send size={48} className="rotate-45" />
              </div>
              <div className="space-y-4">
                <h2 className="text-2xl font-extrabold text-slate-800 tracking-tight">
                  Welcome to Web3!
                </h2>
                <p className="text-slate-500 text-md leading-relaxed px-4">
                  To safely store your digital assets, you need to create a new
                  wallet.
                </p>
              </div>
              <button
                type="button"
                onClick={startOnboarding}
                className="w-full bg-blue-600 text-white text-lg font-bold py-5 rounded-2xl hover:bg-blue-700 transition-colors cursor-pointer"
              >
                Create Wallet
              </button>
            </div>
          )}

          {onboardingStep === "seed" && (
            <div className="flex-1 flex flex-col space-y-6">
              <div className="space-y-2">
                <h2 className="text-xl font-bold">Your Seed Phrase</h2>
                <p className="text-md text-slate-500">
                  Write down these 6 words in a safe place. Never share them
                  with anyone.
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3 pb-4">
                {generatedSeed.map((word, idx) => (
                  <div
                    key={word}
                    className="bg-slate-50 p-3 rounded-2xl flex items-center gap-2"
                  >
                    <span className="text-md font-bold text-slate-400">
                      {idx + 1}
                    </span>
                    <span className="font-mono text-lg font-bold text-slate-700">
                      {word}
                    </span>
                  </div>
                ))}
              </div>

              <button
                type="button"
                onClick={() => setOnboardingStep("verify")}
                className="mt-auto bg-blue-600 text-white text-lg font-bold py-4 rounded-2xl hover:bg-blue-700 transition-colors cursor-pointer"
              >
                I wrote it down, continue
              </button>
            </div>
          )}

          {onboardingStep === "verify" && (
            <div className="flex-1 flex flex-col space-y-6">
              <div className="space-y-2">
                <h2 className="text-xl font-bold">Confirm Phrase</h2>
                <p className="text-md text-slate-500">
                  Enter the missing words to make sure you saved the seed phrase
                  correctly.
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3">
                {Array.from({ length: 6 }).map((_, idx) => {
                  const inputId = `seed-word-${idx}`;
                  return (
                    <div key={inputId} className="space-y-1">
                      <label
                        htmlFor={inputId}
                        className="text-md font-bold text-slate-400 uppercase ml-1"
                      >
                        Word {idx + 1}
                      </label>
                      <input
                        id={inputId}
                        type="text"
                        value={userInput[idx]}
                        onChange={(e) => {
                          const newIn = [...userInput];
                          newIn[idx] = e.target.value;
                          setUserInput(newIn);
                        }}
                        className="w-full bg-slate-50 rounded-xl p-2 font-mono text-lg focus:bg-blue-50 focus:outline-none transition-colors"
                        placeholder="?"
                      />
                    </div>
                  );
                })}
              </div>

              {onboardingError && (
                <p className="text-red-500 text-md font-bold text-center bg-red-50 p-2 rounded-xl animate-shake">
                  ⚠️ {onboardingError}
                </p>
              )}

              <button
                type="button"
                onClick={handleVerifyWallet}
                className="mt-auto bg-emerald-500 text-white text-lg font-bold py-4 rounded-2xl hover:bg-emerald-600 transition-colors cursor-pointer"
              >
                Confirm Wallet
              </button>
            </div>
          )}
        </div>
      )}

      {/* MAIN VIEW (HOME) - Hidden during onboarding */}
      {view === "home" &&
        (scenarioOrder !== 1 || onboardingStep === "finished") && (
          <div className="flex-1 overflow-y-auto pb-8">
            <div className="flex flex-col items-center py-6 bg-slate-50">
              <div className="bg-orange-100 text-orange-800 px-3 py-1 rounded-full text-md font-bold mb-4 flex items-center gap-1">
                Account 1 <span className="text-orange-400">0x71...3fA2</span>
              </div>
              <h1 className="text-4xl font-light mb-1">
                <NumberDisplay value={ethBalance} />{" "}
                <span className="text-xl font-bold text-slate-400">ETH</span>
              </h1>
              <p className="text-slate-500 font-medium mb-6">
                <NumberDisplay
                  value={ethUsdValue}
                  prefix="$"
                  minFractionDigits={2}
                  maxFractionDigits={2}
                />{" "}
                USD
              </p>

              {/* Module 1 - completion info (only if somehow still here) */}
              {scenarioOrder === 1 && onboardingStep === "finished" && (
                <div className="bg-emerald-50 rounded-xl px-4 py-2 text-emerald-700 text-md font-semibold">
                  Wallet created successfully!
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex gap-4 mt-4">
                <button
                  type="button"
                  className="flex flex-col items-center gap-2 group cursor-pointer"
                >
                  <div className="w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors">
                    <ArrowDownToLine size={20} />
                  </div>
                  <span className="text-md font-bold text-blue-500">
                    Receive
                  </span>
                </button>

                {/* Module 2 and others: Send button */}
                {scenarioOrder !== 1 && (
                  <button
                    type="button"
                    onClick={() => setView("send")}
                    className="flex flex-col items-center gap-2 group cursor-pointer"
                  >
                    <div className="w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors">
                      <Send size={20} className="-ml-1" />
                    </div>
                    <span className="text-md font-bold text-blue-500">
                      Send
                    </span>
                  </button>
                )}

                <button
                  type="button"
                  className="flex flex-col items-center gap-2 group cursor-pointer"
                >
                  <div className="w-12 h-12 rounded-full bg-blue-500 text-white flex items-center justify-center group-hover:bg-blue-600 transition-colors">
                    <ArrowRightLeft size={20} />
                  </div>
                  <span className="text-md font-bold text-blue-500">Swap</span>
                </button>
              </div>
            </div>

            {/* Tabs (Tokens / Activity) */}
            <div className="flex bg-white">
              <div className="flex-1 text-center py-3 bg-blue-50 text-blue-500 font-bold text-lg">
                Tokens
              </div>
              <div className="flex-1 text-center py-3 text-slate-500 font-bold text-lg">
                Activity
              </div>
            </div>

            {/* Token List */}
            <div className="p-4 space-y-4">
              {Object.entries(balances).map(([coinId, amount]) => {
                const coin = coins.find((c) => c.id === coinId);
                if (!coin || amount <= 0) return null;
                const usdVal = amount * Number(coin.price || 0);
                return (
                  <div
                    key={coinId}
                    className="flex items-center justify-between group cursor-pointer rounded-2xl px-1 py-2 hover:bg-slate-50 transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className="w-10 h-10 rounded-xl flex items-center justify-center text-white font-bold text-md"
                        style={{ backgroundColor: coin.color || "#64748b" }}
                      >
                        {coin.symbol.slice(0, 2)}
                      </div>
                      <div>
                        <p className="font-bold text-lg text-slate-700">
                          {coin.name}
                        </p>
                        <p className="text-md text-slate-500">
                          <NumberDisplay value={amount} /> {coin.symbol}
                        </p>
                      </div>
                    </div>
                    <p className="font-bold text-lg text-slate-700">
                      <NumberDisplay
                        value={usdVal}
                        prefix="$"
                        minFractionDigits={2}
                        maxFractionDigits={2}
                      />
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        )}

      {/* SEND VIEW - Module 2+ */}
      {view === "send" && (
        <div className="flex-1 flex flex-col px-4 pb-4 animate-in slide-in-from-right-8 duration-200 overflow-y-auto">
          <div className="mb-5">
            <h2 className="text-2xl font-black text-slate-900">Send ETH</h2>
            <p className="text-md text-slate-500 font-medium mt-1">
              Paste the recipient address and confirm the test transfer.
            </p>
          </div>

          <div className="mb-4 rounded-2xl bg-slate-50 p-4">
            <label
              htmlFor="wallet-recipient-address"
              className="text-md font-black text-slate-500 uppercase tracking-wider mb-3 block"
            >
              Recipient Address
            </label>
            <div className="flex items-stretch gap-2">
              <input
                type="text"
                id="wallet-recipient-address"
                placeholder="Paste address (e.g. 0x...)"
                value={addressInput}
                readOnly
                className="min-w-0 flex-1 rounded-xl bg-white px-3 py-3 font-mono text-md text-slate-800 placeholder:text-slate-400 focus:outline-none truncate overflow-hidden"
              />
              {/* Module 2: paste from clipboard button */}
              {scenarioOrder === 2 && (
                <button
                  type="button"
                  onClick={handlePasteFromClipboard}
                  title="Paste from clipboard"
                  className="shrink-0 w-20 flex items-center justify-center gap-1 bg-blue-500 hover:bg-blue-600 text-white text-md font-black px-3 py-3 rounded-xl transition-colors cursor-pointer"
                >
                  <Clipboard size={18} />
                  Paste
                </button>
              )}
            </div>
            {addressInput.length > 0 && addressInput.length < 6 && (
              <p className="text-red-500 text-md mt-3 font-bold">
                Enter a valid address for the test.
              </p>
            )}
          </div>

          <div className="mb-4 rounded-2xl bg-slate-50 p-4">
            <label
              htmlFor="wallet-send-amount"
              className="text-md font-black text-slate-500 uppercase tracking-wider mb-3 block"
            >
              Amount
            </label>
            <div className="relative">
              <input
                type="text"
                id="wallet-send-amount"
                disabled
                value={SEND_AMOUNT.toString()}
                className="w-full bg-white text-slate-900 rounded-xl p-4 pr-16 text-2xl font-black focus:outline-none disabled:opacity-100"
              />
              <span className="absolute right-4 top-1/2 -translate-y-1/2 font-black text-slate-400">
                ETH
              </span>
            </div>
            <p className="text-slate-500 text-md mt-3 font-bold text-right">
              Available: {ethBalance} ETH
            </p>
          </div>

          <p className="text-md text-slate-500 font-medium leading-relaxed px-1">
            This is a training transfer. Check the address before confirming.
          </p>

          <div className="mt-auto pt-4">
            <button
              type="button"
              onClick={handleSend}
              disabled={addressInput.length < 6}
              className="w-full bg-blue-500 disabled:bg-slate-300 disabled:text-slate-500 disabled:cursor-not-allowed hover:bg-blue-600 text-white text-lg font-bold py-4 rounded-full flex items-center justify-center gap-2 transition-colors cursor-pointer"
            >
              Confirm Transaction
            </button>
          </div>
        </div>
      )}

      {/* SUCCESS SCREEN */}
      {view === "success-transfer" && (
        <TransactionSuccess
          title="ETH Sent"
          amount={lastTxAmount}
          symbol="ETH"
          onClose={() => setView("home")}
        />
      )}
    </div>
  );
}
