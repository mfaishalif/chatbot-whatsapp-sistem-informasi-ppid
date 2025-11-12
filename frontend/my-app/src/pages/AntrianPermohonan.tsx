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
import { ArrowDown, ArrowUp, ArrowUpDown, Clock, Pencil } from "lucide-react";
import EmptyState from "@/components/ui/EmptyState";

type SortState = "asc" | "desc" | "none";

type Permohonan = {
  id: number;
  no: number;
  notiket: string;
  pemohon: string;
  durasi: string;
};

export default function AntrianPermohonan() {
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
        const response = await fetch("http://localhost:8000/api/permohonan?status=pending");
        if (!response.ok) {
          throw new Error("Failed to fetch data");
        }
        const result = await response.json();
        setData(result);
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
        const aValue = a[sortConfig.key as keyof Permohonan];
        const bValue = b[sortConfig.key as keyof Permohonan];

        if (aValue < bValue) {
          return sortConfig.direction === "asc" ? -1 : 1;
        }
        if (aValue > bValue) {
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
    <div className="p-4">
      {sortedData.length === 0 ? (
        <EmptyState message="Tidak ada permohonan yang masuk" description="Semua permohonan telah ditinjau atau belum ada permohonan baru." />
      ) : (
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
                      navigate(`/detail/detail$template?id=${row.id}`)
                    }}
                    className="flex items-center justify-start gap-2 hover:opacity-70 transition-opacity"
                    aria-label={`View detail ${row.id}`}
                  >
                    <Pencil className="h-4 w-4 text-neutral-900" />
                    <span>Edit</span>
                  </button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  );
}