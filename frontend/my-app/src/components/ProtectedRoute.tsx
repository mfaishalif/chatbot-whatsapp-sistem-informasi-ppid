/**
 * File: frontend/my-app/src/components/ProtectedRoute.tsx
 * Deskripsi: Komponen wrapper untuk melindungi rute yang memerlukan autentikasi.
 */
import { Navigate, useLocation, Outlet } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

export default function ProtectedRoute() {
    const { isAuthenticated } = useAuth();
    const location = useLocation();

    if (!isAuthenticated) {
        // Redirect ke halaman login tetapi simpan lokasi saat ini yang ingin mereka tuju
        return <Navigate to="/login" state={{ from: location }} replace />;
    }

    return <Outlet />;
}
