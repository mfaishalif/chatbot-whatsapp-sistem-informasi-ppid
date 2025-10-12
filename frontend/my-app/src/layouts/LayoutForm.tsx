/**
 * File: frontend/my-app/src/layouts/LayoutForm.tsx
 * Deskripsi: Layout untuk halaman formulir dan detail permohonan.
 */
import { toast } from "sonner";
import { ClipboardList, Eye, FileText, Info, Mail, ArrowLeft, Check, X } from "lucide-react"
import { Outlet, useLocation, useNavigate, useSearchParams, useParams } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { useState, useEffect } from "react"
import type { Permohonan } from "@/types/permohonan"
import ErrorState from "@/components/ui/ErrorState"

// Komponen header selector - beralih antara tampilan formulir dan detail
const Header = ({ meta, isDetailView, onBack }: { meta: FormMeta; isDetailView?: boolean; onBack?: () => void }) => {
  // Header tampilan detail dengan tombol kembali
  if (isDetailView) {
    return (
      <div className="mb-6">
        <Button
          onClick={onBack}
          variant="outline"
          className="w-fit flex items-center gap-2"
        >
          <ArrowLeft className="w-4 h-4" />
          Kembali
        </Button>
      </div>
    )
  }

  // Header tampilan formulir dengan container biru
  return (
    <div className="bg-blue-700 h-auto lg:h-[256px] p-8 lg:p-16 mb-6">
      <div
        className="text-white gap-8 flex flex-col"
      >
        <h1
          className="mb-2 text-3xl sm:text-4xl lg:text-[48px] font-semibold leading-tight lg:leading-[100%]"
          style={{ letterSpacing: "-1%" }}
        >
          {meta.title}
        </h1>

        <p
          className="text-blue-50 text-sm sm:text-base lg:text-[16px] font-normal leading-relaxed lg:leading-[150%]"
          style={{ letterSpacing: "0%" }}
        >
          {meta.description}
        </p>
      </div>
    </div>
  )
}

type FormMeta = {
  title: string
  description: string
  isDetailView?: boolean
}

const formMetadata: Record<string, FormMeta> = {
  "permohonan-informasi": {
    title: "Permohonan Informasi Publik",
    description: "Ajukan permohonan informasi publik secara online dengan mudah dan transparan sesuai dengan UU No. 14 Tahun 2008"
  },
  "detail": {
    title: "Detail Permohonan Informasi Publik",
    description: "Lihat rincian lengkap permohonan informasi publik Anda",
    isDetailView: true
  },
  // Tambahkan metadata formulir lainnya di sini jika diperlukan
}

// Baru: Komponen selector InfoBox (terpisah). Mengembalikan container responsif (lg:col-span-1).
const InfoBox = ({ formPath, isDetailView, onUpdateStatus, permohonan }: { formPath: string; isDetailView?: boolean; onUpdateStatus?: (status: "approved" | "rejected") => void; permohonan?: Permohonan }) => {
  const baseContainer = "border rounded-lg p-6";

  // Panel info tampilan detail dengan konten berbasis status dinamis
  if (isDetailView) {
    const statusConfig: Record<string, { displayText: string; color: string; }> = {
      "pending": { displayText: "Menunggu Konfirmasi", color: "text-orange-500" },
      "approved": { displayText: "Disetujui", color: "text-green-500" },
      "rejected": { displayText: "Ditolak", color: "text-red-500" },
    };

    const currentStatus = statusConfig[permohonan?.status_permohonan || ""] || { displayText: "Tidak Diketahui", color: "text-gray-500" };
    const isWaitingStatus = permohonan?.status_permohonan === "pending";

    return (
      <div className="lg:col-span-1">
        <div
          className={`${baseContainer} bg-blue-50 border-slate-200`}
        >
          <h2
            className="text-start font-bold text-xl text-blue-700 mb-6 font-inter"
          >
            Tindaki Permohonan Informasi
          </h2>

          <div className="space-y-4 text-sm">
            {/* Item Daftar Status */}
            <div className="flex items-center gap-2">
              <Info className="w-4 h-4 flex-shrink-0" style={{ color: "#3B82F6" }} />
              <span className="font-bold font-inter text-sm text-[#3B82F6]">
                Status: <span className={`${currentStatus.color}`}>{currentStatus.displayText}</span>
              </span>
            </div>

            {/* Item Daftar Durasi */}
            <div className="flex items-center gap-2">
              <Info className="w-4 h-4 flex-shrink-0" style={{ color: "#3B82F6" }} />
              <span className="font-bold font-inter text-sm text-[#3B82F6]">
                {isWaitingStatus ? "Telah Menunggu: " : currentStatus.displayText === "Disetujui" ? "Disetujui dalam" : "Ditolak dalam"} <span>{permohonan?.durasi}</span>
              </span>
            </div>
          </div>

          {/* Tombol Aksi - hanya ditampilkan untuk status Menunggu Konfirmasi */}
          {isWaitingStatus && (
            <div className="mt-6 space-y-3">
              {/* Tombol Setuju */}
              <button
                className="w-full flex items-center justify-center gap-2 bg-green-500 hover:bg-green-600 text-white rounded-md px-4 py-2 text-sm font-medium leading-[150%] tracking-[0.5%]"
                onClick={() => onUpdateStatus && onUpdateStatus("approved")}
              >
                <Check className="w-6 h-6" />
                Setujui Permohonan
              </button>

              {/* Tombol Tolak */}
              <button
                className="w-full flex items-center justify-center gap-2 bg-red-500 hover:bg-red-600 text-white rounded-md px-4 py-2 text-sm font-medium leading-[160%] tracking-[0.5%]"
                onClick={() => onUpdateStatus && onUpdateStatus("rejected")}
              >
                <X className="w-6 h-6" />
                Tolak Permohonan
              </button>
            </div>
          )}
        </div>
      </div>
    )
  }

  // Panel khusus untuk rute "formpermohonan"
  if (formPath === "permohonan-informasi") {
    const steps = [
      { text: "Mengisi data pemohon lengkap (nama, alamat, kontak)", icon: Info },
      { text: "Menjelaskan rincian informasi yang diminta dengan jelas", icon: FileText },
      { text: "Mengunggah dokumen pendukung jika diperlukan (scan KTP, TOR)", icon: Mail },
      { text: "Pantau status secara realtime", icon: Eye },
      { text: "Upload KAK/ToR wajib untuk permohonan Informasi dengan tujuan pengkajian, analisa, pengawasan, kontrol sosial, penelitian, penyelidikan, pengumpulan data, pendampingan, mengawal serta tugas akhir dan sejenisnya", icon: ClipboardList }
    ];

    return (
      <div className="lg:col-span-1">
        <div
          className={`${baseContainer} bg-blue-50 border-slate-200 gap-[25px]`}>
          <h2 className="text-start font-geist font-semibold text-lg text-blue-700 mb-4">Informasi Penting</h2>
          <div className="text-start font-geist font-medium text-sm text-[#3B82F6]">
            <ul className="space-y-2">
              {steps.map(({ text, icon: Icon }, i) => (
                <li
                  key={i}
                  className={`flex items-start gap-2 ${i === steps.length - 1 ? "text-[#F50000]" : "text-[#3B82F6]"
                    }`}
                >
                  <Icon className="w-4 h-4 flex-shrink-0 mt-[2px]" />
                  <span>{text}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    )
  }

  // Panel info default untuk rute lainnya
  return (
    <div className="lg:col-span-1">
      <div className={`${baseContainer} bg-blue-50 border-blue-200`}>
        <h2 className="font-geist font-semibold text-lg text-blue-900 mb-4">Informasi Penting</h2>
        <div className="space-y-4 font-geist text-sm text-blue-800">
          <p>
            Sebelum mengisi formulir, pastikan Anda telah menyiapkan:
          </p>
          <ul className="list-disc pl-4 space-y-2">
            <li>Scan KTP atau identitas resmi lainnya</li>
            <li>Dokumen TOR jika diperlukan (opsional)</li>
            <li>Rincian informasi yang jelas dan spesifik</li>
            <li>Tujuan penggunaan informasi yang valid</li>
          </ul>
          <p className="pt-2">
            Untuk informasi lebih lanjut, silakan hubungi:
          </p>
          <p className="font-geist font-medium">
            Email: ppid@example.com<br />
            Telp: (021) 1234-5678
          </p>
        </div>
      </div>
    </div>
  )
}

export default function LayoutForm() {
  const location = useLocation()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams();
  const { id: paramId } = useParams();
  const permohonanId = searchParams.get("id") || paramId;
  const [permohonan, setPermohonan] = useState<Permohonan | undefined>(undefined);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const formPath = location.pathname.split("/").filter(Boolean).pop() || ""
  const isDetailView = location.pathname.includes("Detail") || location.pathname.includes("detail")

  console.log("DEBUG: pathname:", location.pathname);
  console.log("DEBUG: formPath:", formPath);

  // Map segmen path URL ke kunci metadata
  let metaKey = formPath;
  if (formPath === "permohonan") {
    metaKey = "permohonan-informasi";
  } else if (isDetailView) {
    metaKey = "detail";
  }

  const meta = formMetadata[metaKey] || {
    title: "Formulir Tidak Ditemukan",
    description: "Formulir yang diminta tidak ada"
  }

  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const fetchData = async () => {
      if (!permohonanId) {
        setLoading(false);
        return;
      }

      setLoading(true); // Pastikan loading diset true saat mencoba ulang
      setError(null); // Reset error saat mencoba ulang

      try {
        const response = await fetch(`/api/permohonan/${permohonanId}`);
        if (!response.ok) {
          throw new Error("Gagal mengambil data");
        }
        const result = await response.json();
        setPermohonan(result);
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message);
        } else {
          setError("Terjadi kesalahan yang tidak diketahui");
        }
      } finally {
        setLoading(false);
      }
    };

    if (isDetailView) {
      fetchData();
    } else {
      setLoading(false);
    }
  }, [permohonanId, isDetailView, refreshKey]);

  const handleBack = () => {
    if (permohonan?.status_permohonan === 'pending') {
      navigate('/permohonan/antrian');
    } else {
      navigate('/permohonan/riwayat');
    }
  }

  const handleUpdateStatus = async (status: "approved" | "rejected") => {
    if (!permohonanId) return;

    try {
      const response = await fetch(`/api/permohonan/${permohonanId}/status`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ status }),
      });

      if (response.ok) {
        toast.success(`Permohonan telah ${status === "approved" ? "disetujui" : "ditolak"}.`);
        navigate("/permohonan/antrian");
      } else {
        const errorData = await response.json();
        toast.error(`Gagal memperbarui status: ${errorData.detail || response.statusText}`);
      }
    } catch (error) {
      console.error("Error memperbarui status:", error);
      toast.error("Terjadi kesalahan saat memperbarui status.");
    }
  };

  if (loading) {
    return <div>Memuat...</div>;
  }

  if (error) {
    return (
      <div className="min-h-screen bg-white p-6 flex items-start justify-center pt-20">
        <ErrorState
          message={error}
          onRetry={() => setRefreshKey(prev => prev + 1)}
        />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="w-full max-w-[1072px] mx-auto">
        {/* Header Dinamis - berubah berdasarkan tipe tampilan */}
        <Header meta={meta} isDetailView={isDetailView} onBack={handleBack} />

        {/* Container Layout Responsif */}
        <div className="flex flex-col lg:grid lg:grid-cols-3 gap-6">
          {/* InfoBox — urutan kedua di mobile, ketiga di desktop */}
          <div className="order-2 lg:order-2 lg:col-span-1">
            <InfoBox formPath={formPath} isDetailView={meta.isDetailView} onUpdateStatus={handleUpdateStatus} permohonan={permohonan} />
          </div>

          {/* Container Formulir — urutan ketiga di mobile, kedua di desktop */}
          <div className="order-3 lg:order-1 lg:col-span-2">
            <div className="border rounded-lg p-6 bg-white shadow-sm">
              <Outlet context={{ permohonan }} />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}