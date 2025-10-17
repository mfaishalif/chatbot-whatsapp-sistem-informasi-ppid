/**
 * File: frontend/my-app/src/pages/KelolaScraping.tsx
 * Deskripsi: Halaman untuk mengelola target scraping dan jadwal scraping otomatis.
 */
import { toast } from "sonner";
import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Loader2, Play } from "lucide-react";
import EmptyState from "@/components/ui/EmptyState";
import { Checkbox } from "@/components/ui/checkbox";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

const API_BASE_URL = "/api";

const INTERVALS = [
  { value: "daily", label: "Setiap Hari" },
  { value: "weekly", label: "Setiap Minggu" },
  { value: "monthly", label: "Setiap Bulan" },
  { value: "semester", label: "Setiap Semester" },
  { value: "none", label: "Tidak Ada (Matikan)" },
];

type ScrapingTarget = {
  id: number;
  url: string;
  type: "statis" | "dinamis" | "khusus";
  category: string;
};

export default function KelolaScraping() {
  // State untuk target scraping
  const [targets, setTargets] = useState<ScrapingTarget[]>([]);
  const [selectedTargetIds, setSelectedTargetIds] = useState<number[]>([]);

  // State untuk scraping terjadwal
  const [interval, setInterval] = useState<string>(() => {
    return localStorage.getItem('scrapingInterval') || '';
  });
  const [isSaving, setIsSaving] = useState(false);
  const [isScraping, setIsScraping] = useState(false);
  const [nextRunTime, setNextRunTime] = useState<string | null>(null);
  const [isDeleteDialogOpen, setIsDeleteDialogOpen] = useState(false);

  const fetchScrapingStatus = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/status`);
      if (response.ok) {
        const data = await response.json();
        setIsScraping(data.is_scraping);
      }
    } catch (error) {
      console.warn("Failed to fetch scraping status (service might be down):", error);
      setIsScraping(false);
    }
  };

  useEffect(() => {
    fetchTargets();
    fetchSchedule();

    // Polling status setiap 3 detik
    const statusInterval = window.setInterval(() => {
      fetchScrapingStatus();
    }, 3000);
    fetchScrapingStatus(); // Initial fetch

    return () => window.clearInterval(statusInterval);
  }, []);

  // --- Fungsi untuk Scraping Terjadwal ---

  const fetchSchedule = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/schedule`);
      if (response.ok) {
        const data = await response.json();

        if (data.next_run) {
          setNextRunTime(new Date(data.next_run).toLocaleString("id-ID"));
        } else {
          setNextRunTime(null);
        }

        if (data.interval) {
          setInterval(data.interval);
          localStorage.setItem('scrapingInterval', data.interval);
        } else {
          setInterval('');
          localStorage.removeItem('scrapingInterval');
        }
      }
    } catch (error) {
      console.warn("Failed to fetch schedule:", error);
    }
  };

  const handleSaveSchedule = async () => {
    if (!interval) return;

    if (interval === "none") {
      setIsDeleteDialogOpen(true);
      return;
    }

    setIsSaving(true);
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/schedule`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ interval }),
      });
      const data = await response.json();
      if (response.ok) {
        toast.success(`Jadwal berhasil diatur untuk setiap ${interval}.`);
        setNextRunTime(new Date(data.next_run).toLocaleString("id-ID"));
        setInterval(data.interval);
        localStorage.setItem('scrapingInterval', data.interval);
      } else {
        throw new Error(data.detail || "Failed to save schedule");
      }
    } catch (error) {
      console.error(error);
      toast.error(error instanceof Error ? error.message : "An unknown error occurred");
    } finally {
      setIsSaving(false);
    }
  };

  const confirmDeleteSchedule = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/schedule`, {
        method: "DELETE",
      });
      const data = await response.json();
      if (response.ok) {
        toast.success(data.message);
        setNextRunTime(null);
        setInterval('');
        localStorage.removeItem('scrapingInterval');
      } else {
        throw new Error(data.detail || "Failed to delete schedule");
      }
    } catch (error) {
      console.error(error);
      toast.error(error instanceof Error ? error.message : "An unknown error occurred");
    } finally {
      setIsDeleteDialogOpen(false);
    }
  };

  const handleRunScraping = async (targetIds: number[] = []) => {
    setIsScraping(true);
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target_ids: targetIds }),
      });
      if (response.status === 202) {
        const message = targetIds.length > 0
          ? `Scraping dimulai untuk ${targetIds.length} target terpilih!`
          : "Scraping dimulai untuk SEMUA target!";
        toast.success(message);
        // Segera ambil status untuk memperbarui UI
        fetchScrapingStatus();
      } else if (response.status === 409) {
        toast.error("Proses scraping sedang berjalan. Harap tunggu hingga selesai.");
      } else {
        const errorData = await response.json();
        toast.error(`Gagal memulai scraping: ${errorData.detail || response.statusText}`);
      }
    } catch (error) {
      console.error("Error calling scraping API:", error);
      toast.error("Terjadi kesalahan saat menghubungi server.");
    } finally {
      setIsScraping(false);
    }
  };

  // --- Fungsi untuk Target Scraping ---

  const fetchTargets = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/targets`);
      if (response.ok) {
        const data = await response.json();
        setTargets(data || []);
      } else {
        console.warn("Scraper service unreachable, setting empty targets");
        setTargets([]);
      }
    } catch (error) {
      console.warn("Failed to fetch targets:", error);
      setTargets([]);
    }
  };

  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedTargetIds(targets.map((t) => t.id));
    } else {
      setSelectedTargetIds([]);
    }
  };

  const handleSelectTarget = (id: number, checked: boolean) => {
    if (checked) {
      setSelectedTargetIds((prev) => [...prev, id]);
    } else {
      setSelectedTargetIds((prev) => prev.filter((tid) => tid !== id));
    }
  };

  return (
    <div className="p-6 space-y-8 bg-slate-50/50 min-h-screen">
      {/* Bagian Scraping Terjadwal */}
      <div className="flex flex-col gap-[24px] items-start text-start">
        <div>
          <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900">
            Otomatisasi Perbaruan Basis Pengetahuan
          </h1>
        </div>

        <div className="flex flex-col gap-[10px] w-full">
          <div>
            <div className="font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900">
              Perbaruan Terjadwal Selanjutnya
            </div>
            <span className="block font-geist font-medium text-[14px] leading-[150%] tracking-[1.5%] text-black">
              {nextRunTime || "Tidak ada jadwal aktif"}
            </span>
          </div>

          <div className="flex flex-col gap-[10px]">
            <div className="font-inter font-semibold text-[14px] leading-[20px]">
              Keseringan Perbaruan Otomatis
            </div>
            <div className="flex items-center gap-3">
              <Select value={interval} onValueChange={setInterval}>
                <SelectTrigger aria-label="Pilih Interval Waktu" className="w-[350px] h-[36px]">
                  <SelectValue placeholder="Pilih Interval Waktu" />
                </SelectTrigger>
                <SelectContent>
                  {INTERVALS.map((it) => (
                    <SelectItem key={it.value} value={it.value}>{it.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button disabled={!interval || isSaving} onClick={handleSaveSchedule} className="h-[36px]">
                {isSaving ? <Loader2 className="animate-spin" /> : "Simpan Pilihan"}
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Bagian Target Scraping */}
      <div>
        <div className="flex justify-between items-center mb-4">
          <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900">Kelola Target Scraping</h1>
          <div className="flex items-center gap-4">
            <Button
              variant="outline"
              onClick={() => handleRunScraping(selectedTargetIds)}
              disabled={isScraping || selectedTargetIds.length === 0}
            >
              {isScraping ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Play className="mr-2 h-4 w-4" />
              )}
              Jalankan Terpilih ({selectedTargetIds.length})
            </Button>
            <Button
              onClick={() => handleRunScraping([])}
              disabled={isScraping}
            >
              {isScraping ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Play className="mr-2 h-4 w-4" />
              )}
              Jalankan Semua
            </Button>
          </div>
        </div>
        {targets.length === 0 ? (
          <EmptyState
            message="Belum ada target scraping"
            description="Hubungi administrator untuk menambahkan target scraping."
          />
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[50px] text-center">
                  <Checkbox
                    checked={selectedTargetIds.length === targets.length && targets.length > 0}
                    onCheckedChange={(checked) => handleSelectAll(checked as boolean)}
                  />
                </TableHead>
                <TableHead className="w-[80%] text-left">URL</TableHead>
                <TableHead className="w-[15%] text-center">Aksi</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {targets.map((target) => (
                <TableRow key={target.id}>
                  <TableCell className="text-center">
                    <Checkbox
                      checked={selectedTargetIds.includes(target.id)}
                      onCheckedChange={(checked) => handleSelectTarget(target.id, checked as boolean)}
                    />
                  </TableCell>
                  <TableCell className="text-left font-mono text-sm">{target.url}</TableCell>
                  <TableCell className="text-center">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleRunScraping([target.id])}
                      disabled={isScraping}
                      title="Jalankan scraping untuk target ini"
                    >
                      {isScraping ? (
                        <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                      ) : (
                        <Play className="h-4 w-4 text-green-600" />
                      )}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </div>

      {/* Alert Dialog untuk Menghapus Jadwal */}
      <AlertDialog open={isDeleteDialogOpen} onOpenChange={setIsDeleteDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Matikan Jadwal Scraping?</AlertDialogTitle>
            <AlertDialogDescription>
              Apakah Anda yakin ingin mematikan jadwal scraping otomatis? Sistem tidak akan lagi memperbarui data secara berkala.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Batal</AlertDialogCancel>
            <AlertDialogAction onClick={confirmDeleteSchedule} className="bg-red-600 hover:bg-red-700">
              Matikan
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}