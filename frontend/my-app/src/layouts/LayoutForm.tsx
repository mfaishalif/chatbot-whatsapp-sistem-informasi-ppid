import { ClipboardList, Eye, FileText, Info, Mail, ArrowLeft, Check, X } from "lucide-react"
import { Outlet, useLocation, useNavigate } from "react-router-dom"
import { Button } from "@/components/ui/button"

// Header selector component - switches between form and detail views
const Header = ({ formPath, isDetailView, onBack }: { formPath: string; isDetailView?: boolean; onBack?: () => void }) => {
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
  const formMetaForHeader = formPath.startsWith("f$") ? {
    title: "Permohonan Informasi Publik",
    description: "Ajukan permohonan informasi publik secara online dengan mudah dan transparan sesuai dengan UU No. 14 Tahun 2008"
  } : {
    title: "Form Not Found",
    description: "The requested form does not exist"
  }

  return (
    <div className="bg-blue-700 h-auto lg:h-[256px] p-8 lg:p-16 mb-6">
      <div
        className="text-white gap-8 flex flex-col"
      >
        <h1
          className="mb-2 text-3xl sm:text-4xl lg:text-[48px] font-semibold leading-tight lg:leading-[100%]"
          style={{ letterSpacing: "-1%" }}
        >
          {formMetaForHeader.title}
        </h1>

        <p
          className="text-blue-50 text-sm sm:text-base lg:text-[16px] font-normal leading-relaxed lg:leading-[150%]"
          style={{ letterSpacing: "0%" }}
        >
          {formMetaForHeader.description}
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
  "fpip": {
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
const InfoBox = ({ formPath, isDetailView }: { formPath: string; isDetailView?: boolean }) => {
  const baseContainer = "border rounded-lg p-6";
  
  // Detail view info panel with dynamic status-based content
  if (isDetailView) {
    // TODO: Parse pathname to determine status from route
    // Expected routes:
    // - /detail$template → "Menunggu Konfirmasi"
    // - /detail$disetujui → "Disetujui"
    // - /detail$ditolak → "Ditolak"
    const pathname = window.location.pathname;
    const pathSegments = pathname.split("/").filter(Boolean);
    const lastSegment = pathSegments[pathSegments.length - 1] || "";
    
    let statusKey = "template"; // default
    if (lastSegment.includes("disetujui")) {
      statusKey = "disetujui";
    } else if (lastSegment.includes("ditolak")) {
      statusKey = "ditolak";
    } else if (lastSegment.includes("template")) {
      statusKey = "template";
    }
    
    // Map status key to display text and colors
    // TODO: Backend implementation - fetch actual status and duration from permohonan data
    // Replace hardcoded values with:
    // - status from permohonan.status attribute
    // - duration from permohonan.duration attribute
    const statusConfig: Record<string, { displayText: string; color: string; duration: string }> = {
      "template": { displayText: "Menunggu Konfirmasi", color: "text-orange-500", duration: "2 hari" },
      "disetujui": { displayText: "Disetujui", color: "text-green-500", duration: "2 hari" },
      "ditolak": { displayText: "Ditolak", color: "text-red-500", duration: "2 hari" },
    };
    
    // TODO: Backend implementation - use actual data instead of hardcoded values
    // const currentStatus = statusConfig[permohonan.status] || statusConfig[statusKey];
    // Apply duration from permohonan.duration attribute
    const currentStatus = statusConfig[statusKey];
    const isWaitingStatus = statusKey === "template";
    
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
                {isWaitingStatus ? "Telah Menunggu: " : currentStatus.displayText === "Disetujui" ? "Disetujui dalam" : "Ditolak dalam"} <span>{currentStatus.duration}</span>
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
                onClick={() => {
                  // TODO: Backend implementation for approving permohonan
                  console.log("Setuju action - pending backend implementation")
                }}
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
                onClick={() => {
                  // TODO: Backend implementation for rejecting permohonan
                  console.log("Tolak action - pending backend implementation")
                }}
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
  if (formPath.startsWith("f$")) {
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
        className={`${baseContainer} bg-blue-50 border-slate-200 gap-[25px]`}
        style={{ fontFamily: "inter"}}
        >
          <h2 className="text-start font-bold text-xl text-blue-700 mb-4">Informasi Penting</h2>
          <div className="text-start font-bold text-sm text-[#3B82F6]">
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
        <h2 className="font-semibold text-lg text-blue-900 mb-4">Informasi Penting</h2>
        <div className="space-y-4 text-sm text-blue-800">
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
          <p className="font-medium">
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
  const formPath = location.pathname.split("/").pop() || ""
  const isDetailView = location.pathname.includes("Detail") || location.pathname.includes("detail")
  const meta = formMetadata[formPath.startsWith("f$") ? "fpip" : isDetailView ? "detail" : ""] || {
    title: "Form Not Found",
    description: "The requested form does not exist"
  }

  const handleBack = () => {
    navigate(-1)
  }

  return (
    <div className="min-h-screen bg-white p-6">
      <div className="w-full max-w-[1072px] mx-auto">
        {/* Dynamic Header - changes based on view type */}
        <Header formPath={formPath} isDetailView={isDetailView} onBack={handleBack} />

        {/* Responsive Layout Container */}
        <div className="flex flex-col lg:grid lg:grid-cols-3 gap-6">
          {/* InfoBox — comes second on mobile, third on desktop */}
          <div className="order-2 lg:order-2 lg:col-span-1">
            <InfoBox formPath={formPath} isDetailView={meta.isDetailView} />
          </div>

          {/* Form Container — comes third on mobile, second on desktop */}
          <div className="order-3 lg:order-1 lg:col-span-2">
            <div className="border rounded-lg p-6 bg-white shadow-sm">
              <Outlet />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}