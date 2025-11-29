import React from "react"
import ReactDOM from "react-dom/client"
import { BrowserRouter, Routes, Route } from "react-router-dom"
import Sidebar from "./layouts/LayoutSidebar"
import Form from "./layouts/LayoutForm"
import Beranda from "./pages/Beranda"
import DaftarInformasi from "./pages/DaftarInformasi"
import FormPermohonan from "./pages/FormPermohonan"
import DetailPermohonan from "./pages/DetailPermohonan"
import "./index.css"
import AntrianPermohonan from "./pages/AntrianPermohonan"
import LoginPage from "./pages/loginPage"
import KelolaScraping from "./pages/KelolaScraping"
import RiwayatPermohonan from "./pages/RiwayatPermohonan"
import TambahkanInformasi from "./pages/TambahkanInformasi"
import DetailInformasi from "./pages/DetailInformasi"
import { Toaster } from "@/components/ui/sonner"

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <Toaster position="top-center" />
    <BrowserRouter>
      <Routes>
        {/* Login route */}
        <Route path="/login" element={
          <div className="min-h-screen min-w-screen flex items-center justify-center bg-neutral-100">
            <LoginPage />
          </div>
        } />

        {/* Form routes (Standalone) */}
        <Route path="/form" element={<Form />}>
          <Route path="permohonan" element={<FormPermohonan />} />
        </Route>

        {/* Sidebar routes */}
        <Route element={<Sidebar />}>
          <Route path="/" element={<Beranda />} />
          <Route path="/beranda" element={<Beranda />} />

          {/* Permohonan Group */}
          <Route path="/permohonan">
            <Route path="antrian" element={<AntrianPermohonan />} />
            <Route path="riwayat" element={<RiwayatPermohonan />} />
            <Route path="buat" element={<FormPermohonan />} />
            <Route element={<Form />}>
              <Route path="detail/:id" element={<DetailPermohonan />} />
            </Route>
          </Route>

          {/* Informasi Group */}
          <Route path="/informasi">
            <Route path="daftar" element={<DaftarInformasi />} />
            <Route path="tambah" element={<TambahkanInformasi />} />
            <Route path="detail/:informasiId" element={<DetailInformasi />} />
          </Route>

          <Route path="/kelola-scraping" element={<KelolaScraping />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
)
