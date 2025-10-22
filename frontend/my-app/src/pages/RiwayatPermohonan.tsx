/**
 * File: frontend/my-app/src/pages/RiwayatPermohonan.tsx
 * Deskripsi: Halaman untuk menampilkan riwayat permohonan informasi yang telah selesai (disetujui atau ditolak).
 */
import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { DataTable } from "@/components/ui/data-table";
import type { ColumnDef, PaginationState } from "@tanstack/react-table";
import { ArrowUpDown, Check, Clock, Eye, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import EmptyState from "@/components/ui/EmptyState";
import ErrorState from "@/components/ui/ErrorState";

type Permohonan = {
  id: number;
  no: number;
  notiket: string;
  pemohon: string;
  status_permohonan: string;
  durasi: string;
};

type PaginatedResponse = {
  items: Permohonan[];
  total: number;
};

export default function RiwayatPermohonan() {
  const navigate = useNavigate();
  const [data, setData] = useState<Permohonan[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // State paginasi
  const [pagination, setPagination] = useState<PaginationState>({
    pageIndex: 0,
    pageSize: 10,
  });
  const [pageCount, setPageCount] = useState(0);

  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null); // Reset error saat mencoba ulang
      try {
        const skip = pagination.pageIndex * pagination.pageSize;
        const limit = pagination.pageSize;
        const response = await fetch(
          `/api/permohonan?status=approved,rejected&skip=${skip}&limit=${limit}`
        );

        if (!response.ok) {
          throw new Error("Gagal mengambil data");
        }

        const result: PaginatedResponse = await response.json();
        setData(result.items);
        setPageCount(Math.ceil(result.total / pagination.pageSize));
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

    fetchData();
  }, [pagination, refreshKey]);

  const columns: ColumnDef<Permohonan>[] = [
    {
      accessorKey: "no",
      header: "No",
      size: 50,
      cell: ({ row }) => {
        return <div className="text-center">{row.original.no}</div>;
      },
    },
    {
      accessorKey: "notiket",
      header: ({ column }) => {
        return (
          <Button
            variant="ghost"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
            className="p-0 hover:bg-transparent"
          >
            Nomor Tiket
            <ArrowUpDown className="ml-2 h-4 w-4" />
          </Button>
        );
      },
      cell: ({ row }) => <div className="text-start">{row.getValue("notiket")}</div>,
    },
    {
      accessorKey: "pemohon",
      header: ({ column }) => {
        return (
          <Button
            variant="ghost"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
            className="p-0 hover:bg-transparent"
          >
            Nama Pemohon
            <ArrowUpDown className="ml-2 h-4 w-4" />
          </Button>
        );
      },
      cell: ({ row }) => <div className="text-start">{row.getValue("pemohon")}</div>,
    },
    {
      accessorKey: "status_permohonan",
      header: ({ column }) => {
        return (
          <div className="flex justify-end">
            <Button
              variant="ghost"
              onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
              className="p-0 hover:bg-transparent"
            >
              Status
              <ArrowUpDown className="ml-2 h-4 w-4" />
            </Button>
          </div>
        );
      },
      cell: ({ row }) => {
        const status = row.getValue("status_permohonan") as string;
        return (
          <div className="flex justify-end">
            {status === "approved" ? (
              <div className="flex items-center gap-2 text-green-500">
                <Check className="h-4 w-4" />
                <span>Disetujui</span>
              </div>
            ) : status === "rejected" ? (
              <div className="flex items-center gap-2 text-red-500">
                <X className="h-4 w-4" />
                <span>Ditolak</span>
              </div>
            ) : (
              <span>{status}</span>
            )}
          </div>
        );
      },
    },
    {
      accessorKey: "durasi",
      header: ({ column }) => {
        return (
          <div className="flex justify-end">
            <Button
              variant="ghost"
              onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
              className="p-0 hover:bg-transparent"
            >
              Lama Menunggu
              <ArrowUpDown className="ml-2 h-4 w-4" />
            </Button>
          </div>
        );
      },
      cell: ({ row }) => {
        return (
          <div className="flex items-center justify-end gap-2">
            <Clock className="h-4 w-4 text-neutral-900" />
            <span>{row.getValue("durasi")}</span>
          </div>
        );
      },
    },
    {
      id: "actions",
      header: "",
      size: 100,
      cell: ({ row }) => {
        return (
          <button
            onClick={() => {
              navigate(`/permohonan/detail/${row.original.id}`);
            }}
            className="flex items-center justify-start gap-2 hover:opacity-70 transition-opacity  text-blue-600"
            aria-label={`Lihat riwayat ${row.original.id}`}
          >
            <Eye className="h-4 w-4" />
            <span>Lihat</span>
          </button>
        );
      },
    },
  ];

  if (loading && data.length === 0) {
    return <div>Memuat...</div>;
  }

  if (error) {
    return (
      <ErrorState
        message={error}
        onRetry={() => setRefreshKey(prev => prev + 1)}
      />
    );
  }

  return (
    <div className="w-full">
      <DataTable
        columns={columns}
        data={data}
        manualPagination={true}
        pageCount={pageCount}
        pagination={pagination}
        onPaginationChange={setPagination}
        hideSearch={true}
        emptyState={
          <EmptyState
            message="Belum ada riwayat permohonan"
            description="Belum ada permohonan yang disetujui atau ditolak."
          />
        }
        hideSelectionCount={true}
      />
    </div>
  );
}
