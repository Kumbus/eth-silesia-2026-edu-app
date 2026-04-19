"use client";

import Cookies from "js-cookie";
import { Check, Copy } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { use, useEffect, useRef, useState } from "react";
import LocationBackground from "@/components/shared/LocationBackground";
import Modal from "@/components/ui/Modal";
import { useDialogStore } from "@/store/useDialogStore";
import { useGameStore } from "@/store/useGameStore";
import { useSmartphoneStore } from "@/store/useSmartphoneStore";
import { useUserStore } from "@/store/useUserStore";

interface TaskPageProps {
  params: Promise<{ id: string }>;
}

export default function TaskPage({ params }: TaskPageProps) {
  const { id } = use(params);
  const { taskCompleted, togglePhone, resetTask, setScenarioId } =
    useSmartphoneStore();
  const slug = id;
  const { showDialog } = useDialogStore();
  const { unlockNextLevel, markModuleAsCompleted } = useGameStore();
  const { addXp } = useUserStore();

  const [_alreadyPassed, setAlreadyPassed] = useState(false);
  const [scenarioOrder, setScenarioOrder] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);
  const completionSyncedRef = useRef(false);
  const completionDialogShownRef = useRef(false);

  // Demo address to copy for the transfer task
  const DEMO_ADDRESS = "0x742d35Cc6634C0532925a3b8D4C9C2F4e9b7e3F1";

  useEffect(() => {
    // Clear taskCompleted when leaving this screen back to the map
    return () => resetTask();
  }, [resetTask]);

  useEffect(() => {
    const checkProgress = async () => {
      try {
        const token = Cookies.get("access_token");
        const scenarioRes = await fetch(
          `http://localhost:8000/api/scenarios/${id}`,
          {
            headers: token ? { Authorization: `Bearer ${token}` } : {},
          },
        );
        if (scenarioRes.ok) {
          const scenarioData = await scenarioRes.json();
          if (scenarioData.progress?.task_passed) {
            setAlreadyPassed(true);
          }
          if (scenarioData.order !== undefined) {
            setScenarioOrder(scenarioData.order);
          }
        }
      } catch {}
    };
    checkProgress();
  }, [id]);

  useEffect(() => {
    if (!taskCompleted || completionSyncedRef.current) {
      return;
    }

    completionSyncedRef.current = true;

    const finishScenarioTask = async () => {
      try {
        const token = Cookies.get("access_token");
        const res = await fetch(
          `http://localhost:8000/api/scenarios/${id}/task/complete`,
          {
            method: "POST",
            headers: token ? { Authorization: `Bearer ${token}` } : {},
          },
        );

        if (res.ok) {
          const data = await res.json();
          if (data.xp_gained) {
            addXp(data.xp_gained);
          }
        }
      } catch (e) {
        console.error("Error while finishing task", e);
      }

      markModuleAsCompleted(id);
      unlockNextLevel();
    };

    finishScenarioTask();
  }, [taskCompleted, id, markModuleAsCompleted, unlockNextLevel, addXp]);

  useEffect(() => {
    if (
      !taskCompleted ||
      scenarioOrder === null ||
      scenarioOrder === 3 ||
      completionDialogShownRef.current
    ) {
      return;
    }

    completionDialogShownRef.current = true;
    showDialog(
      [
        "Amazing! You completed the task!",
        "A new path on the map is now open to you.",
      ],
      "ETH Mermaid",
    );
  }, [taskCompleted, scenarioOrder, showDialog]);

  const handleOpenPhone = async () => {
    try {
      const token = Cookies.get("access_token");
      const res = await fetch(
        `http://localhost:8000/api/scenarios/${id}/task`,
        {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        },
      );
      if (res.ok) {
        const data = await res.json();
        // Extract 'content' from each object
        const dialogContents = data.map(
          (item: { content: string }) => item.content,
        );

        if (dialogContents.length > 0) {
          showDialog(dialogContents, "ETH Mermaid");
        }
      }
    } catch (error) {
      console.error("Error fetching tasks:", error);
    }

    // Register the scenario ID in the store - the wallet checks what to validate
    setScenarioId(id);
    togglePhone();
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-center z-20 p-6  overflow-y-auto pb-24 relative">
      <LocationBackground slug={slug} />
      <Modal>
        <div className="w-full bg-slate-200 h-3 rounded-full overflow-hidden">
          <div className="bg-emerald-500 w-full h-full rounded-full transition-all duration-500"></div>
        </div>

        <div className="w-full max-w-xl p-8 sm:p-10 rounded-2xl flex flex-col items-center justify-center">
          {!taskCompleted ? (
            <>
              <div className="w-20 h-20  rounded-2xl flex items-center justify-center mx-auto mb-6 transform">
                <Image
                  src="/images/icons/phone.svg"
                  alt="phone"
                  width={40}
                  height={40}
                />
              </div>
              <h2 className="text-3xl font-extrabold text-white mb-4">
                {scenarioOrder === 2
                  ? "Transfer ETH safely"
                  : "Practice Makes Perfect"}
              </h2>
              <p className="text-white mb-8 text-lg">
                {scenarioOrder === 2
                  ? "Copy the wallet address, open your phone, and send the test transfer."
                  : "Follow the instructions to move forward."}
              </p>

              {/* Module 2: address block to copy */}
              {scenarioOrder === 2 && (
                <div className="mb-8 text-left rounded-2xl bg-white/10 p-5">
                  <div className="flex items-start justify-between gap-4 mb-4">
                    <div>
                      <p className="text-md font-bold text-white uppercase tracking-wider">
                        Recipient wallet
                      </p>
                      <p className="text-md text-white/70 mt-1">
                        Use this exact address in the wallet app.
                      </p>
                    </div>
                    <div className="shrink-0 rounded-xl bg-emerald-400/15 px-3 py-2 text-right">
                      <p className="text-md font-black text-emerald-200">
                        0.01 ETH
                      </p>
                    </div>
                  </div>

                  <div className="rounded-xl bg-black/20 p-4">
                    <code className="block text-md font-mono text-white break-all leading-relaxed">
                      {DEMO_ADDRESS}
                    </code>
                  </div>

                  <button
                    type="button"
                    onClick={async () => {
                      await navigator.clipboard.writeText(DEMO_ADDRESS);
                      setCopied(true);
                      setTimeout(() => setCopied(false), 2000);
                    }}
                    title="Copy address"
                    className={`mt-4 w-full inline-flex items-center justify-center gap-2 px-4 py-3 rounded-xl text-md font-black transition-colors cursor-pointer ${
                      copied
                        ? "bg-emerald-300 text-slate-950"
                        : "bg-white text-slate-950 hover:bg-emerald-100"
                    }`}
                  >
                    {copied ? (
                      <>
                        <Check size={18} /> Copied
                      </>
                    ) : (
                      <>
                        <Copy size={18} /> Copy address
                      </>
                    )}
                  </button>

                  <p className="text-md text-white/75 mt-4 font-medium leading-relaxed">
                    After copying it, open the phone, choose Send, paste the
                    address, and confirm the transfer.
                  </p> 
                </div>
              )}

              <button
                type="button"
                onClick={handleOpenPhone}
                className="w-full sm:w-auto inline-flex items-center justify-center gap-3 bg-emerald-500 text-white px-10 py-5 rounded-2xl font-bold hover:scale-105 transition-all cursor-pointer"
              >
                Open Phone
              </button>
            </>
          ) : (
            <>
              <div className="w-20 h-20  rounded-2xl flex text-center items-center justify-center mx-auto mb-6 transform">
                <Image
                  src="/images/icons/trophy.svg"
                  alt="trophy"
                  width={80}
                  height={80}
                />
              </div>
              <h2 className="text-3xl font-extrabold text-white mb-4">
                You did it!
              </h2>
              <p className="text-white text-center mb-8 text-lg">
                You completed the task perfectly. A new location on the map has
                been unlocked!
              </p>

              <Link
                href="/map"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-3 bg-emerald-500 text-white px-10 py-5 rounded-2xl font-bold hover:scale-105 transition-all cursor-pointer"
              >
                Back to Map
              </Link>
            </>
          )}
        </div>
      </Modal>
    </div>
  );
}
