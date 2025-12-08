/**
 * File: frontend/my-app/src/pages/AntrianPermohonan-old.tsx
 * Deskripsi: Halaman antrian permohonan versi lama (deprecated).
 * Catatan: File ini mungkin tidak lagi digunakan dan digantikan oleh AntrianPermohonan.tsx.
 */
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
import { ArrowDown, ArrowUp, ArrowUpDown, Clock, Pencil } from "lucide-react";

type SortState = "asc" | "desc" | "none";

export default function AntrianPermohonan() {
  const navigate = useNavigate();
  const [sortConfig, setSortConfig] = useState<{
    key: string;
    direction: SortState;
  }>({ key: "", direction: "none" });

  // Data (sekarang masih template)
  // TODO: Ganti dengan panggilan API dari database yang sama:
  // const { data } = await apiClient.get('/api/permintaan');
  // Filter data dengan status "menunggu"
  // const filteredData = data.filter(item => item.status === "menunggu");
  // Kemudian preprocess menjadi hashmap untuk lookup cepat berdasarkan id
  // const dataMap = new Map(filteredData.map(item => [item.id, item]));
  // Ketika edit dipanggil untuk id tertentu, gunakan dataMap.get(id)
  const [data] = useState(
    Array.from({ length: 10 }, (_, i) => ({
      id: i + 1,
      no: i + 1,
      notiket: `0${i + 12}/PPID/VI/2025`,
      pemohon: `Pemohon ${i + 1}`,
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
      {/* enforce column widths reliably */}
      <colgroup>
        {/* base weights: 30, 184, 184, 184, 124 (total = 706) */}
        <col style={{ width: "4.2493%" }} />
        <col style={{ width: "26.0597%" }} />
        <col style={{ width: "26.0597%" }} />
        <col style={{ width: "26.0597%" }} />
        <col style={{ width: "17.5443%" }} />
      </colgroup>
      {data.length === 0 && (
        <TableCaption className="text-neutral-700 text-base py-8">
          Tidak ada data permintaan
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
              <button onClick={() => cycleSort("notiket")} aria-label="Urutkan nomor">
                {renderSortIcon("notiket")}
              </button>
            </div>
          </TableHead>

          <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold">
            <div className="flex items-center gap-2">
              <span>Nama Pemohon</span>
              <button onClick={() => cycleSort("pemohon")} aria-label="Urutkan pemohon">
                {renderSortIcon("pemohon")}
              </button>
            </div>
          </TableHead>

          <TableHead className="px-2 py-2 text-neutral-900 text-sm font-semibold text-end">
            <div className="flex items-center justify-end gap-2">
              <span>Lama Menunggu</span>
              <button onClick={() => cycleSort("durasi")} aria-label="Urutkan lama">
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
                  // TODO: Implementasi backend - navigasi ke halaman detail dengan ID permohonan spesifik
                  // Ganti rute hardcoded dengan rute dinamis berdasarkan row.id
                  // Contoh: navigate(`/detail/detail$template?id=${row.id}`)
                  // Halaman DetailPermohonan harus mengambil data permohonan menggunakan row.id
                  // dan menampilkan status dari atribut permohonan.status
                  navigate("/detail/detail$template")
                }}
                className="flex items-center justify-start gap-2 hover:opacity-70 transition-opacity"
                aria-label={`Lihat detail ${row.id}`}
              >
                <Pencil className="h-4 w-4 text-neutral-900" />
                <span>Edit</span>
              </button>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
