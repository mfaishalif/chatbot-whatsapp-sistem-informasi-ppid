import { ClipboardList, Eye, FileText, Info, Mail } from "lucide-react"
import { Outlet, useLocation } from "react-router-dom"

type FormMeta = {
  title: string
  description: string
}

const formMetadata: Record<string, FormMeta> = {
  "fpip": {
    title: "Permohonan Informasi Publik",
    description: "Ajukan permohonan informasi publik secara online dengan mudah dan transparan sesuai dengan UU No. 14 Tahun 2008"
  },
  // Add more form metadata here as needed
}

// New: InfoBox selector component (detached). Returns the responsive container (lg:col-span-1).
const InfoBox = ({ formPath }: { formPath: string }) => {
  const baseContainer = "border rounded-lg p-6";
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
  const formPath = location.pathname.split("/").pop() || ""
  const meta = formMetadata[formPath.startsWith("f$") ? "fpip" : ""] || {
    title: "Form Not Found",
    description: "The requested form does not exist"
  }

  return (
    // outer padding provides a minimum gap on small screens;
    // inner max-w centers the content and caps width at 1072px
    <div className="min-h-screen bg-white p-6">
      <div className="w-full max-w-[1072px] mx-auto">
        {/* Header Container */}
        <div className="bg-blue-700 h-[256px] p-16 mb-6">
          {/* Geist text style applied inline (fallback to system sans) */}
          <div
            className="text-white gap-8 flex flex-col"
            style={{ fontFamily: "Geist, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif" }}
          >
            <h1
              className="mb-2"
              style={{ fontSize: "48px", fontWeight: 600, lineHeight: "100%", letterSpacing: "-1%" }}
            >
              {meta.title}
            </h1>

            <p
              className="text-blue-50"
              style={{ fontSize: "16px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0%" }}
            >
              {meta.description}
            </p>
          </div>
        </div>

        {/* Content Container with Form and Info Box */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Form Container - Takes 2/3 of space on large screens */}
          <div className="lg:col-span-2">
            <div className="border rounded-lg p-6 bg-white shadow-sm">
              <Outlet />
            </div>
          </div>

          {/* Replaced inline info box with detached selector */}
          <InfoBox formPath={formPath} />
        </div>
      </div>
    </div>
  )
}