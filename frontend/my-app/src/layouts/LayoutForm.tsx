import { toast } from "sonner";
import { ClipboardList, Eye, FileText, Info, Mail, ArrowLeft, Check, X } from "lucide-react"
import { Outlet, useLocation, useNavigate, useSearchParams } from "react-router-dom"
import { Button } from "@/components/ui/button"
import { useState, useEffect } from "react"
import type { Permohonan } from "@/types/permohonan"

// Header selector component - switches between form and detail views
const Header = ({ meta, isDetailView, onBack }: { meta: FormMeta; isDetailView?: boolean; onBack?: () => void }) => {
  // Detail view header with back button
  if (isDetailView) {
    return (
      <div className="mb-6">
        <Button 
          onClick={onBack}
          variant="outline"
          className="w-fit flex items-center gap-2"
        >
          <ArrowLeft className="w-4 h-4" />
          Previous
        </Button>
      </div>
    )
  }

  // Form view header with blue container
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
  // Add more form metadata here as needed
}

// New: InfoBox selector component (detached). Returns the responsive container (lg:col-span-1).
const InfoBox = ({ formPath, isDetailView, onUpdateStatus, permohonan }: { formPath: string; isDetailView?: boolean; onUpdateStatus?: (status: "approved" | "rejected") => void; permohonan?: Permohonan }) => {
  const baseContainer = "border rounded-lg p-6";
  
  // Detail view info panel with dynamic status-based content
  if (isDetailView) {
    const statusConfig: Record<string, { displayText: string; color: string; }> = {
      "pending": { displayText: "Menunggu Konfirmasi", color: "text-orange-500" },
      "approved": { displayText: "Disetujui", color: "text-green-500" },
      "rejected": { displayText: "Ditolak", color: "text-red-500" },
    };
    
    const currentStatus = statusConfig[permohonan?.status_permohonan || ""] || { displayText: "Unknown", color: "text-gray-500" };
    const isWaitingStatus = permohonan?.status_permohonan === "pending";
    
    return (
      <div className="lg:col-span-1">
        <div 
          className={`${baseContainer} bg-blue-50 border-slate-200`}
        >
          <h2 
            className="text-start font-bold text-xl text-blue-700 mb-6"
            style={{ fontFamily: "inter" }}
          >
            Tindaki Permohonan Informasi
          </h2>
          
          <div className="space-y-4 text-sm">
            {/* Status List Item */}
            <div className="flex items-center gap-2">
              <Info className="w-4 h-4 flex-shrink-0" style={{ color: "#3B82F6" }} />
              <span className="font-bold" style={{ fontFamily: "inter", fontSize: "14px", color: "#3B82F6", fontWeight: 700 }}>
                Status: <span className={`${currentStatus.color}`}>{currentStatus.displayText}</span>
              </span>
            </div>
            
            {/* Duration List Item */}
            <div className="flex items-center gap-2">
              <Info className="w-4 h-4 flex-shrink-0" style={{ color: "#3B82F6" }} />
              <span className="font-bold" style={{ fontFamily: "inter", fontSize: "14px", color: "#3B82F6", fontWeight: 700 }}>
                {isWaitingStatus ? "Telah Menunggu: " : currentStatus.displayText === "Disetujui" ? "Disetujui dalam" : "Ditolak dalam"} <span>{permohonan?.durasi}</span>
              </span>
            </div>
          </div>
          
          {/* Action Buttons - only shown for Menunggu Konfirmasi status */}
          {isWaitingStatus && (
            <div className="mt-6 space-y-3">
              {/* Setuju Button */}
              <button
                className="w-full flex items-center justify-center gap-2 bg-green-500 hover:bg-green-600 text-white rounded-md px-4 py-2"
                style={{
                  fontSize: "14px",
                  fontWeight: 500,
                  lineHeight: "150%",
                  letterSpacing: "0.5%"
                }}
                onClick={() => onUpdateStatus && onUpdateStatus("approved")}
              >
                <Check className="w-6 h-6" />
                Setujui Permohonan
              </button>
              
              {/* Tolak Button */}
              <button
                className="w-full flex items-center justify-center gap-2 bg-red-500 hover:bg-red-600 text-white rounded-md px-4 py-2"
                style={{
                  fontSize: "14px",
                  fontWeight: 500,
                  lineHeight: "160%",
                  letterSpacing: "0.5%"
                }}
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
  
  // Special panel for the "formpermohonan" route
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
                  className={`flex items-start gap-2 ${
                    i === steps.length - 1 ? "text-[#F50000]" : "text-[#3B82F6]"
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

  // Default info panel for other routes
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
  const permohonanId = searchParams.get("id");
  const [permohonan, setPermohonan] = useState<Permohonan | undefined>(undefined);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const formPath = location.pathname.split("/").pop() || ""
  const isDetailView = location.pathname.includes("Detail") || location.pathname.includes("detail")
  const meta = formMetadata[formPath.startsWith("f$") ? "permohonan-informasi" : isDetailView ? "detail" : formPath] || {
    title: "Form Not Found",
    description: "The requested form does not exist"
  }

  useEffect(() => {
    const fetchData = async () => {
      if (!permohonanId) {
        setLoading(false);
        return;
      }

      try {
        const response = await fetch(`http://localhost:8000/api/permohonan/${permohonanId}`);
        if (!response.ok) {
          throw new Error("Failed to fetch data");
        }
        const result = await response.json();
        setPermohonan(result);
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message);
        } else {
          setError("An unknown error occurred");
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
  }, [permohonanId, isDetailView]);

  const handleBack = () => {
    navigate(-1)
  }

  const handleUpdateStatus = async (status: "approved" | "rejected") => {
    if (!permohonanId) return;

    try {
      const response = await fetch(`http://localhost:8000/api/permohonan/${permohonanId}/status`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ status }),
      });

      if (response.ok) {
        toast.success(`Permohonan has been ${status}.`);
        navigate("/AntrianPermohonan");
      } else {
        const errorData = await response.json();
        toast.error(`Failed to update status: ${errorData.detail || response.statusText}`);
      }
    } catch (error) {
      console.error("Error updating status:", error);
      toast.error("An error occurred while updating the status.");
    }
  };

  if (loading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error: {error}</div>;
  }
  
  return (
    <div className="min-h-screen bg-white p-6">
      <div className="w-full max-w-[1072px] mx-auto">
        {/* Dynamic Header - changes based on view type */}
        <Header meta={meta} isDetailView={isDetailView} onBack={handleBack} />

        {/* Responsive Layout Container */}
        <div className="flex flex-col lg:grid lg:grid-cols-3 gap-6">
          {/* InfoBox — comes second on mobile, third on desktop */}
          <div className="order-2 lg:order-2 lg:col-span-1">
            <InfoBox formPath={formPath} isDetailView={meta.isDetailView} onUpdateStatus={handleUpdateStatus} permohonan={permohonan} />
          </div>

          {/* Form Container — comes third on mobile, second on desktop */}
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