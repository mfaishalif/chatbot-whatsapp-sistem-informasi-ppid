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
import { Badge } from "@/components/ui/badge";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "@/components/ui/dialog";
import {
  AlertDialog,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { MoreHorizontal, Loader2, Trash2, Terminal } from "lucide-react";
import EmptyState from "@/components/ui/EmptyState";

const API_BASE_URL = "http://localhost:8000/api";

const INTERVALS = [
  { value: "daily", label: "Setiap Hari" },
  { value: "weekly", label: "Setiap Minggu" },
  { value: "monthly", label: "Setiap Bulan" },
  { value: "semester", label: "Setiap Semester" },
];

type ScrapingTarget = {
  id: number;
  url: string;
  type: "statis" | "dinamis" | "khusus";
};


export default function KelolaScraping() {
  // State for scraping targets
  const [targets, setTargets] = useState<ScrapingTarget[]>([]);
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [isAlertDialogOpen, setIsAlertDialogOpen] = useState(false);
  const [currentTarget, setCurrentTarget] = useState<ScrapingTarget | null>(null);
  const [targetToDelete, setTargetToDelete] = useState<ScrapingTarget | null>(null);

  // State for scheduled scraping
  const [interval, setInterval] = useState<string>(() => {
    return localStorage.getItem('scrapingInterval') || '';
  });
  const [isSaving, setIsSaving] = useState(false);
  const [isScraping, setIsScraping] = useState(false);
  const [nextRunTime, setNextRunTime] = useState<string | null>(null);

  useEffect(() => {
    fetchTargets();
    fetchSchedule();
  }, []);

  // --- Functions for Scheduled Scraping ---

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
      console.error("Failed to fetch schedule:", error);
    }
  };

  const handleSaveSchedule = async () => {
    if (!interval) return;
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

  const handleDeleteSchedule = async () => {
    if (!window.confirm("Apakah Anda yakin ingin membatalkan jadwal scraping otomatis?")) return;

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
    }
  };

  const handleRunManualScraping = async () => {
    setIsScraping(true);
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      if (response.status === 202) {
        toast.success("Proses scraping berhasil dimulai di background!");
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

  // --- Functions for Scraping Targets ---

  const fetchTargets = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/targets`);
      const data = await response.json();
      setTargets(data);
    } catch (error) {
      console.error("Failed to fetch targets:", error);
    }
  };

  const handleAddClick = () => {
    setCurrentTarget(null);
    setIsDialogOpen(true);
  };

  const handleEditClick = (target: ScrapingTarget) => {
    setCurrentTarget(target);
    setIsDialogOpen(true);
  };

  const handleDeleteClick = (target: ScrapingTarget) => {
    setTargetToDelete(target);
    setIsAlertDialogOpen(true);
  };

  const handleDialogClose = () => {
    setIsDialogOpen(false);
    setCurrentTarget(null);
  };

  const handleSaveTarget = async (url: string, type: "statis" | "dinamis" | "khusus") => {
    const method = currentTarget ? "PUT" : "POST";
    const endpoint = currentTarget
      ? `${API_BASE_URL}/scraping/targets/${currentTarget.id}`
      : `${API_BASE_URL}/scraping/targets`;

    try {
      const response = await fetch(endpoint, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url, type }),
      });
      if (response.ok) {
        fetchTargets();
        handleDialogClose();
      } else {
        console.error("Failed to save target");
      }
    } catch (error) {
      console.error("Failed to save target:", error);
    }
  };

  const confirmDelete = async () => {
    if (!targetToDelete) return;
    try {
      const response = await fetch(
        `${API_BASE_URL}/scraping/targets/${targetToDelete.id}`,
        {
          method: "DELETE",
        }
      );
      if (response.ok) {
        fetchTargets();
        setIsAlertDialogOpen(false);
        setTargetToDelete(null);
      } else {
        console.error("Failed to delete target");
      }
    } catch (error) {
      console.error("Failed to delete target:", error);
    }
  };

  return (
    <div className="p-6 space-y-8">
      {/* Scheduled Scraping Section */}
      <div className="flex flex-col gap-[24px] items-start text-start">
        <div>
          <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900">
            Otomatisasi Perbaruan KnowledgeBase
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
              {nextRunTime && (
                <Button variant="outline" size="icon" onClick={handleDeleteSchedule} className="h-[36px] w-[36px]">
                  <Trash2 className="text-red-600" />
                </Button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Scraping Targets Section */}
      <div>
        <div className="flex justify-between items-center mb-4">
          <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900">Kelola Target Scraping</h1>
          <div className="flex items-center gap-4">
            <Button onClick={handleRunManualScraping} disabled={isScraping}>
              {isScraping ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Terminal className="mr-2 h-4 w-4" />
              )}
              Jalankan Scraping Manual
            </Button>
            <Button onClick={handleAddClick}>+ Tambah URL</Button>
          </div>
        </div>
        {targets.length === 0 ? (
          <EmptyState
            message="Belum ada target scraping"
            description={
              <span>
                Belum ada URL yang ditambahkan. <span className="text-blue-500 cursor-pointer hover:underline" onClick={handleAddClick}>Tambah URL baru</span> untuk mulai scraping.
              </span>
            }
          />
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[60%] text-left">URL</TableHead>
                <TableHead className="w-[20%] text-center">Jenis Halaman</TableHead>
                <TableHead className="w-[20%] text-center">Aksi</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {targets.map((target) => (
                <TableRow key={target.id}>
                  <TableCell className="w-[60%] text-left">{target.url}</TableCell>
                  <TableCell className="w-[20%] text-center">
                    <Badge variant={target.type === "statis" ? "default" : target.type === "khusus" ? "outline" : "secondary"}>
                      {target.type}
                    </Badge>
                  </TableCell>
                  <TableCell className="w-[20%] text-center">
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" className="h-8 w-8 p-0">
                          <span className="sr-only">Open menu</span>
                          <MoreHorizontal className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem onClick={() => handleEditClick(target)}>
                          Ubah
                        </DropdownMenuItem>
                        <DropdownMenuItem
                          onClick={() => handleDeleteClick(target)}
                          className="text-red-600"
                        >
                          Hapus
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </div>

      {/* Dialogs */}
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {currentTarget ? "Ubah URL" : "Tambah URL Baru"}
            </DialogTitle>
          </DialogHeader>
          <URLForm
            currentTarget={currentTarget}
            onSave={handleSaveTarget}
            onCancel={handleDialogClose}
          />
        </DialogContent>
      </Dialog>

      <AlertDialog open={isAlertDialogOpen} onOpenChange={setIsAlertDialogOpen}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Konfirmasi Hapus</AlertDialogTitle>
            <AlertDialogDescription>
              Apakah Anda yakin ingin menghapus URL ini?
              <br />
              <span className="font-semibold">{targetToDelete?.url}</span>
              <br />
              Tindakan ini tidak dapat diurungkan.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <Button variant="outline" onClick={() => setIsAlertDialogOpen(false)}>Batal</Button>
            <Button variant="destructive" onClick={confirmDelete}>Ya, Hapus</Button>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
}

function URLForm({
  currentTarget,
  onSave,
  onCancel,
}: {
  currentTarget: ScrapingTarget | null;
  onSave: (url: string, type: "statis" | "dinamis" | "khusus") => void;
  onCancel: () => void;
}) {
  const [url, setUrl] = useState("");
  const [type, setType] = useState<"statis" | "dinamis" | "khusus">("statis");

  useEffect(() => {
    if (currentTarget) {
      setUrl(currentTarget.url);
      setType(currentTarget.type);
    } else {
      setUrl("");
      setType("statis");
    }
  }, [currentTarget]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave(url, type);
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="grid gap-4 py-4">
        <div className="grid grid-cols-4 items-center gap-4">
          <Label htmlFor="url" className="text-right">
            URL
          </Label>
          <Input
            id="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="col-span-3"
          />
        </div>
        <div className="grid grid-cols-4 items-center gap-4">
          <Label htmlFor="type" className="text-right">
            Jenis Halaman
          </Label>
          <Select value={type} onValueChange={(value) => setType(value as "statis" | "dinamis" | "khusus")}>
            <SelectTrigger className="col-span-3">
              <SelectValue placeholder="Pilih jenis halaman..." />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="statis">Statis</SelectItem>
              <SelectItem value="dinamis">Dinamis</SelectItem>
              <SelectItem value="khusus">Khusus (Specialized)</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>
      <DialogFooter>
        <Button type="button" variant="ghost" onClick={onCancel}>
          Batal
        </Button>
        <Button type="submit">Simpan Perubahan</Button>
      </DialogFooter>
    </form>
  );
}