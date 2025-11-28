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

        {/* Form routes grouped under /form/* */}
        <Route path="/form" element={<Form />}>
          <Route path="permohonan-informasi" element={<FormPermohonan />} />
        </Route>

        {/* Detail routes - same structure as form routes but under /detail/* */}
        <Route element={<Sidebar />}>
          <Route path="/detail" element={<Form />}>
            <Route path="detail$template" element={<DetailPermohonan />} />
            <Route path="detail$disetujui" element={<DetailPermohonan />} />
            <Route path="detail$ditolak" element={<DetailPermohonan />} />
          </Route>
        </Route>

        {/* Sidebar routes - all other routes use sidebar layout */}
        <Route element={<Sidebar />}>
          <Route path="/Beranda" element={<Beranda />} />
          <Route path="/DetailInformasi/:informasiId" element={<DetailInformasi />} />
          <Route path="/DaftarInformasi" element={<DaftarInformasi />} />
          <Route path="/TambahkanInformasi" element={<TambahkanInformasi />} />
          <Route path="/AntrianPermohonan" element={<AntrianPermohonan />} />
          <Route path="/RiwayatPermohonan" element={<RiwayatPermohonan />} />
          <Route path="/KelolaScraping" element={<KelolaScraping />} />
          <Route path="/FormPermohonan" element={<FormPermohonan />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
)
