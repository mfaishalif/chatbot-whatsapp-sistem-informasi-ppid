import { useState, useEffect, useMemo } from "react";
import { useNavigate } from "react-router-dom";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ArrowDown, ArrowUp, ArrowUpDown, Check, Clock, Eye, X } from "lucide-react";
import EmptyState from "@/components/ui/EmptyState";

type SortState = "asc" | "desc" | "none";

type Permohonan = {
  id: number;
  no: number;
  notiket: string;
  pemohon: string;
  status: string;
  durasi: string;
};

export default function RiwayatPermohonan() {
  const navigate = useNavigate();
  const [sortConfig, setSortConfig] = useState<{
    key: string;
    direction: SortState;
  }>({ key: "", direction: "none" });

  const [data, setData] = useState<Permohonan[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [approvedResponse, rejectedResponse] = await Promise.all([
          fetch("http://localhost:8000/api/permohonan?status=approved"),
          fetch("http://localhost:8000/api/permohonan?status=rejected"),
        ]);

        if (!approvedResponse.ok || !rejectedResponse.ok) {
          throw new Error("Failed to fetch data");
        }

        const approvedData = await approvedResponse.json();
        const rejectedData = await rejectedResponse.json();

        const combinedData = [...approvedData, ...rejectedData].map((item, index) => ({
          ...item,
          no: index + 1,
          status: item.status_permohonan === 'approved' ? 'Disetujui' : 'Ditolak',
        }));

        setData(combinedData);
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

    fetchData();
  }, []);

  const sortedData = useMemo(() => {
    const sortableItems = [...data];
    if (sortConfig.direction !== "none") {
      sortableItems.sort((a, b) => {
        if (a[sortConfig.key as keyof Permohonan] < b[sortConfig.key as keyof Permohonan]) {
          return sortConfig.direction === "asc" ? -1 : 1;
        }
        if (a[sortConfig.key as keyof Permohonan] > b[sortConfig.key as keyof Permohonan]) {
          return sortConfig.direction === "asc" ? 1 : -1;
        }
        return 0;
      });
    }
    return sortableItems;
  }, [data, sortConfig]);

  const cycleSort = (key: string) => {
    if (sortConfig.key !== key) {
      setSortConfig({ key, direction: "asc" });
    } else {
      if (sortConfig.direction === "asc")
        setSortConfig({ key, direction: "desc" });
      else if (sortConfig.direction === "desc")
        setSortConfig({ key, direction: "none" });
      else setSortConfig({ key, direction: "asc" });
    }
  };

  const renderSortIcon = (key: string) => {
    const direction = sortConfig.key === key ? sortConfig.direction : "none";
    if (direction === "asc") return <ArrowUp className="h-4 w-4" />;
    if (direction === "desc") return <ArrowDown className="h-4 w-4" />;
    return <ArrowUpDown className="h-4 w-4 opacity-50" />;
  };

  if (loading) {
    return <div>Loading...</div>;
  }

  if (error) {
    return <div>Error: {error}</div>;
  }

  return (
    <>
      {sortedData.length === 0 ? (
        <EmptyState message="Tidak ada riwayat permohonan" description="Belum ada permohonan yang disetujui atau ditolak." />
      ) : (
        <Table className="w-full table-fixed">
          <TableHeader>
            <TableRow>
              <TableHead className="text-center px-2 py-2 text-neutral-900 text-sm font-semibold">
                No
              </TableHead>

              <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold">
                <div className="flex items-start gap-2">
                  <span>Nomor Tiket</span>
                  <button onClick={() => cycleSort("notiket")} aria-label="Sort nomor">
                    {renderSortIcon("notiket")}
                  </button>
                </div>
              </TableHead>

              <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold">
                <div className="flex items-center gap-2">
                  <span>Nama Pemohon</span>
                  <button onClick={() => cycleSort("pemohon")} aria-label="Sort pemohon">
                    {renderSortIcon("pemohon")}
                  </button>
                </div>
              </TableHead>

              <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold text-end">
                <div className="flex items-center justify-end gap-2">
                  <span>Status</span>
                  <button onClick={() => cycleSort("status")} aria-label="Sort status">
                    {renderSortIcon("status")}
                  </button>
                </div>
              </TableHead>

              <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold text-end">
                <div className="flex items-center justify-end gap-2">
                  <span>Lama Menunggu</span>
                  <button onClick={() => cycleSort("durasi")} aria-label="Sort lama">
                    {renderSortIcon("durasi")}
                  </button>
                </div>
              </TableHead>

              <TableHead className="w-6 px-2 py-2"></TableHead>
            </TableRow>
          </TableHeader>

          <TableBody>
            {sortedData.map((row) => (
              <TableRow key={row.id}>
                <TableCell
                  className="px-2 py-2 font-semibold"
                >
                  {row.no}
                </TableCell>
                <TableCell
                  className="text-start px-2 py-2 font-normal"
                  style={{ fontSize: 14, lineHeight: 1.5, letterSpacing: "0.5%" }}
                >
                  {row.notiket}
                </TableCell>
                <TableCell
                  className="text-start px-2 py-2 font-normal"
                >
                  {row.pemohon}
                </TableCell>
                <TableCell
                  className="text-end px-2 py-2 font-normal"
                >
                  {row.status === "Disetujui" ? (
                    <div className="flex items-center justify-end gap-2 text-green-500">
                      <Check className="h-4 w-4" />
                      <span>Disetujui</span>
                    </div>
                  ) : row.status === "Ditolak" ? (
                    <div className="flex items-center justify-end gap-2 text-red-500">
                      <X className="h-4 w-4" />
                      <span>Ditolak</span>
                    </div>
                  ) : (
                    row.status
                  )}
                </TableCell>
                <TableCell
                  className="text-end px-2 py-2 font-normal"
                >
                  <div className="flex items-center justify-end gap-2">
                    <Clock className="h-4 w-4 text-neutral-900" />
                    <span>{row.durasi}</span>
                  </div>
                </TableCell>
                <TableCell
                  className="text-start px-6 py-2 font-normal"
                >
                  <button
                    onClick={() => {
                      navigate(`/detail/detail$${row.status.toLowerCase()}?id=${row.id}`)
                    }}
                    className="flex items-center justify-start gap-2 hover:opacity-70 transition-opacity"
                    aria-label={`View riwayat ${row.id}`}
                  >
                    <Eye className="h-4 w-4 text-neutral-900" />
                    <span>View</span>
                  </button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </>
  );
}
