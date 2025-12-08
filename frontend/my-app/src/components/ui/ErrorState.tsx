/**
 * File: frontend/my-app/src/components/ui/ErrorState.tsx
 * Deskripsi: Komponen UI untuk menampilkan status error.
 */
import React from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ErrorStateProps {
    title?: string;
    message?: string;
    onRetry?: () => void;
}

const ErrorState: React.FC<ErrorStateProps> = ({
    title = "Terjadi Kesalahan",
    message = "Gagal memuat data. Silakan coba lagi.",
    onRetry,
}) => {
    return (
        <div className="flex flex-col items-center justify-center py-12 text-center text-neutral-500">
            <AlertCircle className="h-12 w-12 mb-4 text-red-500" />
            <h3 className="text-xl font-semibold mb-2 text-neutral-900">{title}</h3>
            <p className="text-sm mb-6 max-w-md mx-auto">{message}</p>
            {onRetry && (
                <Button onClick={onRetry} variant="outline" className="gap-2">
                    <RefreshCw className="h-4 w-4" />
                    Coba Lagi
                </Button>
            )}
        </div>
    );
};

export default ErrorState;
