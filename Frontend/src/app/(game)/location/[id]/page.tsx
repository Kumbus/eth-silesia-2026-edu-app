import { cookies } from "next/headers";
import Image from "next/image";
import LocationBackground from "@/components/shared/LocationBackground";
import { PlayButton } from "@/components/ui/ActionButtons";
import Modal from "@/components/ui/Modal";

interface LocationPageProps {
  params: Promise<{ id: string }>;
}

const locationFallbacks: Record<
  string,
  { title: string; description: string; themeColor: string }
> = {
  intro: {
    title: "Intro",
    description:
      "Get ready for a new challenge! Start the tutorial to learn more.",
    themeColor: "sky",
  },
  transfers: {
    title: "Transfer i kryptoportfel",
    description:
      "Get ready for a new challenge! Start the tutorial to learn more.",
    themeColor: "sky",
  },
  defi: {
    title: "DeFi",
    description:
      "Get ready for a new challenge! Start the tutorial to learn more.",
    themeColor: "sky",
  },
};

export default async function LocationStartPage({ params }: LocationPageProps) {
  const { id } = await params;
  const cookieStore = await cookies();
  const token = cookieStore.get("access_token")?.value;

  let location = locationFallbacks[id] ?? {
    title: "Unknown Location",
    description:
      "Get ready for a new challenge! Start the tutorial to learn more.",
    themeColor: "slate",
  };

  try {
    const res = await fetch(`http://localhost:8000/api/scenarios/${id}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      cache: "no-store", // ensures data is fresh
    });
    if (res.ok) {
      const data = await res.json();
      location = {
        title: data.title || location.title,
        description: data.description || location.description,
        themeColor: "sky",
      };
    }
  } catch (e) {
    console.error("Fetch error:", e);
  }

  return (
    <div className="flex-1 flex items-center justify-center p-6 bg-linear-to-b from-slate-200 to-slate-50 relative">
      <LocationBackground slug={id} />

      <Modal className="max-w-2xl w-full rounded-3xl p-8 sm:p-12 text-center relative z-20 overflow-hidden shadow-xl">
        <div className="flex justify-center mb-6">
          <Image
            src="/images/icons/hat.svg"
            alt="book"
            width={96}
            height={96}
            className="w-24 h-24"
          />
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold text-white mb-4 tracking-tight">
          {location.title}
        </h1>
        <p className="text-lg text-white font-[600] mb-10 leading-relaxed">
          {location.description}
        </p>

        <div className="flex flex-col sm:flex-row justify-center items-center gap-4 sm:gap-6 mb-12">
          <PlayButton href={`/location/${id}/tutorial`}>Start</PlayButton>
        </div>
      </Modal>
      <div />
    </div>
  );
}
