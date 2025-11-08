import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
  TableCaption,
} from "@/components/ui/table";
import { ArrowDown, ArrowUp, ArrowUpDown, Check, Clock, Eye, X } from "lucide-react";

type SortState = "asc" | "desc" | "none";

export default function RiwayatPermohonan() {
  const navigate = useNavigate();
  const [sortConfig, setSortConfig] = useState<{
    key: string;
    direction: SortState;
  }>({ key: "", direction: "none" });

  // Data (sekarang masih template)
  // TODO: Replace dengan API call dari database yang sama:
  // const { data } = await apiClient.get('/api/permintaan');
  // Filter data dengan status "Disetujui" atau "Ditolak"
  // const filteredData = data.filter(item => item.status === "disetujui" || item.status === "ditolak");
  // Kemudian preprocess menjadi hashmap untuk lookup cepat berdasarkan id
  // const dataMap = new Map(filteredData.map(item => [item.id, item]));
  // Ketika view dipanggil untuk id tertentu, gunakan dataMap.get(id)
  const [data] = useState(
    Array.from({ length: 10 }, (_, i) => ({
      id: i + 1,
      no: i + 1,
      notiket: `0${i + 12}/PPID/VI/2025`,
      pemohon: `Pemohon ${i + 1}`,
      status: i % 2 === 0 ? "Disetujui" : "Ditolak",
      durasi: `${i % 3 + 1} hari`,
    }))
  );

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

  return (
    <Table className="w-full table-fixed">
      {/* base weights: 30, 184, 184, 184, 184, 124 (total = 890) */}
      <colgroup>
        <col style={{ width: "3.37%" }} />
        <col style={{ width: "20.67%" }} />
        <col style={{ width: "20.67%" }} />
        <col style={{ width: "20.67%" }} />
        <col style={{ width: "20.67%" }} />
        <col style={{ width: "13.93%" }} />
      </colgroup>
      {data.length === 0 && (
        <TableCaption className="text-neutral-700 text-base py-8">
          Tidak ada data riwayat permintaan
        </TableCaption>
      )}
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
        {data.map((row) => (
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
              className="text-start px-2 py-2 font-normal"
            >
              {row.status === "Disetujui" ? (
                <div className="flex items-center gap-2 text-green-500">
                  <Check className="h-4 w-4" />
                  <span>Disetujui</span>
                </div>
              ) : row.status === "Ditolak" ? (
                <div className="flex items-center gap-2 text-red-500">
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
                  // TODO: Backend implementation - navigate to detail page with specific permohonan ID
                  // Replace hardcoded route with dynamic route based on row.id and row.status
                  // Example: navigate(`/detail/detail$${row.status.toLowerCase()}?id=${row.id}`)
                  // The DetailPermohonan page should fetch permohonan data using row.id
                  // and display status and duration from permohonan.status and permohonan.duration attributes
                  navigate(row.status === "Disetujui" ? "/detail/detail$disetujui" : "/detail/detail$ditolak")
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
  );
}
