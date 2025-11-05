import React from "react"
import ReactDOM from "react-dom/client"
import { BrowserRouter, Routes, Route } from "react-router-dom"
import Navbar from "./layouts/LayoutNavbar" // old layout with navbar
import Sidebar from "./layouts/LayoutSidebar" // new layout with sidebar
import Form from "./layouts/LayoutForm"
import DaftarInformasi from "./pages/DaftarInformasi"
import FormPermohonan from "./pages/FormPermohonan"
import "./index.css"
import AntrianPermohonan from "./pages/AntrianPermohonan"
import LoginPage from "./pages/loginPage"
import KelolaScraping from "./pages/KelolaScraping"
import RiwayatPermohonan from "./pages/RiwayatPermohonan"

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <BrowserRouter>
      <Routes>
        {/* All other routes use Navbar layout */}
        <Route path="/*" element={
          <div className="centered-navbar">
            <Navbar />
          </div>
        } />

        {/* All routes in pages directory uses sidebar layout */}
        {/* Login route */}
        <Route path="/login" element={
          <div className="min-h-screen min-w-screen flex items-center justify-center bg-neutral-100">
            <LoginPage />
          </div>
        } />

        {/* Form routes grouped under /form/* */}
        <Route path="/form" element={<Form />}>
          <Route path="f$template" element={<FormPermohonan />} />
        </Route>

        {/* All routes in pages directory uses sidebar layout */}
        <Route element={<Sidebar />}>
          <Route path="/DaftarInformasi" element={<DaftarInformasi />} />
          <Route path="/AntrianPermohonan" element={<AntrianPermohonan />} />
          <Route path="/RiwayatPermohonan" element={<RiwayatPermohonan />} />
          <Route path="/KelolaScraping" element={<KelolaScraping />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
)
