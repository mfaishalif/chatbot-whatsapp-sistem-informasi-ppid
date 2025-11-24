// src/components/ui/EmptyState.tsx
import React from "react";
import { PackageX } from "lucide-react";

interface EmptyStateProps {
  message?: string;
  description?: React.ReactNode;
}

const EmptyState: React.FC<EmptyStateProps> = ({
  message = "Tidak ada data ditemukan",
  description = "Coba periksa kembali filter atau tambahkan data baru.",
}) => {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-center text-neutral-500">
      <PackageX className="h-12 w-12 mb-4" />
      <h3 className="text-xl font-semibold mb-2">{message}</h3>
      <p className="text-sm">{description}</p>
    </div>
  );
};

export default EmptyState;
