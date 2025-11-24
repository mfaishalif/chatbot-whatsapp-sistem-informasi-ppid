import { useState, useEffect } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import { toast } from 'sonner';
import { Check, ChevronsUpDown, Save, ArrowLeft, Trash2, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from '@/components/ui/command';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog';

const API_BASE_URL = "http://localhost:8000/api";

const categories = [
    { value: 'berkala', label: 'Berkala' },
    { value: 'setiap-saat', label: 'Setiap Saat' },
    { value: 'berita-serta-merta', label: 'Berita Serta Merta' },
    { value: 'covid-19', label: 'Covid-19' },
    { value: 'profil', label: 'Profil' },
    { value: 'regulasi', label: 'Regulasi' },
    { value: 'layanan', label: 'Layanan' },
    { value: 'daftar-informasi-publik', label: 'Daftar Informasi Publik' },
];

const initialFormData = {
  namaInformasi: '',
  kategori: '',
  konten: '',
  penulis: '',
  tanggalTerbit: '',
  sumber: '',
  tags: '',
};

export default function DetailInformasi() {
  console.log("Component rendering start...");
  const { informasiId: paramId } = useParams<{ informasiId: string }>();
  const [searchParams] = useSearchParams();
  const queryId = searchParams.get('id');
  const informasiId = paramId || queryId;
  const navigate = useNavigate();

  console.log("informasiId from useParams:", paramId);
  console.log("informasiId from query:", queryId);
  console.log("Final informasiId:", informasiId);

  const [openKategori, setOpenKategori] = useState(false);
  const [formData, setFormData] = useState(initialFormData);
  const [isEdited, setIsEdited] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    console.log(`[Effect] Triggered. ID: ${informasiId}`);

    if (!informasiId) {
        console.log("[Effect] No informasiId, redirecting");
        toast.error("ID Informasi tidak valid.");
        setIsLoading(false);
        navigate('/DaftarInformasi');
        return;
    }

    setIsLoading(true);
    console.log(`[Fetch] Starting fetch for ID: ${informasiId}`);
    fetch(`${API_BASE_URL}/informasi/${informasiId}`)
        .then(response => {
            console.log("[Fetch] Got response:", response.status, response.statusText);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log("[Fetch] Parsed data:", data);
            setFormData({
                namaInformasi: data.title || '',
                kategori: data.category || '',
                konten: data.content || '',
                penulis: data.author || '',
                tanggalTerbit: data.published_date ? new Date(data.published_date).toISOString().split('T')[0] : '',
                sumber: data.source_url || '',
                tags: data.tags ? data.tags.join(', ') : '',
            });
            setIsLoading(false);
            console.log("[Fetch] Data loaded successfully");
        })
        .catch(error => {
            console.error("[Fetch] Caught an error:", error);
            toast.error(`Gagal memuat data: ${error.message}`);
            setIsLoading(false);
            navigate('/DaftarInformasi');
        });

  }, [informasiId, navigate]);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    setIsEdited(true);
  };

  const handleCategoryChange = (value: string) => {
    setFormData((prev) => ({
      ...prev,
      kategori: value,
    }));
    setIsEdited(true);
  };

  const handleBack = () => {
    navigate('/DaftarInformasi');
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid) {
      toast.error('Silakan isi semua kolom yang wajib diisi.');
      return;
    }
    setIsSaving(true);
    try {
      const response = await fetch(`${API_BASE_URL}/informasi/${informasiId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Gagal menyimpan perubahan.');
      }
      toast.success('Informasi berhasil diperbarui!');
      setIsEdited(false);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Terjadi kesalahan.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    setIsDeleting(true);
    try {
      const response = await fetch(`${API_BASE_URL}/informasi/${informasiId}`, {
        method: 'DELETE',
      });
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Gagal menghapus informasi.');
      }
      toast.success('Informasi berhasil dihapus.');
      navigate('/DaftarInformasi');
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Terjadi kesalahan.');
    } finally {
      setIsDeleting(false);
    }
  };

  const isFormValid =
    formData.namaInformasi.trim() !== '' &&
    formData.kategori !== '' &&
    formData.konten.trim() !== '';

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader2 className="h-8 w-8 animate-spin" />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6 p-[25px]">
      <Button
        onClick={handleBack}
        variant="outline"
        className="w-fit h-fit items-start px-4 py-2 gap-2 bg-neutral-100 text-neutral-900 border-none hover:bg-neutral-200"
      >
        <ArrowLeft className="h-6 w-6" />
        <span className="font-inter font-medium text-sm">Kembali ke Daftar Informasi</span>
      </Button>

      <header
        className="font-inter font-medium text-xl text-start"
        style={{ fontSize: '20px', lineHeight: '150%', letterSpacing: '1.5%', color: 'rgb(0, 0, 0)' }}
      >
        Detail Informasi Publik
      </header>

      <form onSubmit={handleSave} className="flex flex-col gap-6">
        <div className="flex gap-7 w-full">
          <div className="flex flex-col gap-2 flex-1 min-w-[468px]">
            <Label className="flex items-center gap-1">
              <span className="font-inter font-medium text-sm">Nama Informasi</span>
              <span className="text-red-500">*</span>
            </Label>
            <Input
              type="text" name="namaInformasi" value={formData.namaInformasi} onChange={handleInputChange}
              placeholder="Masukkan nama informasi"
              className="font-inter font-medium text-sm"
            />
          </div>
          <div className="flex flex-col gap-2 w-[200px]">
            <Label className="flex items-center gap-1">
              <span className="font-inter font-medium text-sm">Kategori</span>
              <span className="text-red-500">*</span>
            </Label>
            <Popover open={openKategori} onOpenChange={setOpenKategori}>
              <PopoverTrigger asChild>
                <Button variant="outline" role="combobox" aria-expanded={openKategori} className="justify-between font-inter font-medium text-sm">
                  {formData.kategori ? categories.find((cat) => cat.value === formData.kategori)?.label : 'Pilih kategori...'}
                  <ChevronsUpDown className="opacity-50" />
                </Button>
              </PopoverTrigger>
              <PopoverContent className="p-0" style={{ width: 'var(--radix-popover-trigger-width)' }}>
                <Command>
                  <CommandInput placeholder="Cari kategori..." className="h-9" />
                  <CommandList>
                    <CommandEmpty>Tidak ada kategori yang ditemukan.</CommandEmpty>
                    <CommandGroup>
                      {categories.map((category) => (
                        <CommandItem key={category.value} value={category.value}
                          onSelect={(currentValue) => {
                            handleCategoryChange(currentValue === formData.kategori ? '' : currentValue);
                            setOpenKategori(false);
                          }}
                        >
                          {category.label}
                          <Check className={cn('ml-auto', formData.kategori === category.value ? 'opacity-100' : 'opacity-0')} />
                        </CommandItem>
                      ))}
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <Label className="flex items-center gap-1">
            <span className="font-inter font-medium text-sm">Konten</span>
            <span className="text-red-500">*</span>
          </Label>
          <Textarea name="konten" value={formData.konten} onChange={handleInputChange} placeholder="Masukkan konten informasi"
            className="font-inter font-medium resize-none text-sm" rows={5}
          />
        </div>

        <div className="flex gap-7 w-full">
          <div className="flex flex-col gap-2 flex-1">
            <Label className="font-inter font-medium text-sm">Penulis</Label>
            <Input type="text" name="penulis" value={formData.penulis} onChange={handleInputChange} placeholder="Masukkan nama penulis" className="font-inter font-medium text-sm" />
          </div>
          <div className="flex flex-col gap-2">
            <Label className="font-inter font-medium text-sm">Tanggal Terbit</Label>
            <Input type="date" name="tanggalTerbit" value={formData.tanggalTerbit} onChange={handleInputChange} className="font-inter font-medium text-sm" />
          </div>
        </div>

        <div className="flex flex-col gap-2">
          <Label className="font-inter font-medium text-sm">Sumber</Label>
          <Input type="text" name="sumber" value={formData.sumber} onChange={handleInputChange} placeholder="Masukkan sumber informasi" className="font-inter font-medium text-sm" />
        </div>

        <div className="flex flex-col gap-2">
          <Label className="font-inter font-medium text-sm">Tags</Label>
          <Input type="text" name="tags" value={formData.tags} onChange={handleInputChange} placeholder="pisahkan, dengan, koma" className="font-inter font-medium text-sm" />
        </div>
      </form>

      <div className="flex gap-2">
        <Button onClick={handleSave} disabled={!isFormValid || !isEdited || isSaving}
          className="flex-1 h-10 font-inter font-medium flex items-center justify-center gap-2 bg-green-500 text-white hover:bg-green-600 disabled:bg-neutral-400"
        >
          {isSaving ? <Loader2 className="h-6 w-6 animate-spin" /> : <Save size={24} />}
          <span>Simpan Perubahan</span>
        </Button>

        <AlertDialog>
          <AlertDialogTrigger asChild>
            <Button variant="destructive" disabled={isDeleting}
              className="flex-1 h-10 font-inter font-medium flex items-center justify-center gap-2"
            >
              {isDeleting ? <Loader2 className="h-6 w-6 animate-spin" /> : <Trash2 size={24} />}
              <span>Hapus</span>
            </Button>
          </AlertDialogTrigger>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Apakah Anda yakin?</AlertDialogTitle>
              <AlertDialogDescription>
                Tindakan ini tidak dapat dibatalkan. Ini akan menghapus informasi secara permanen dari server.
              </AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel>Batal</AlertDialogCancel>
              <AlertDialogAction onClick={handleDelete} className="bg-red-500 hover:bg-red-600">Lanjutkan</AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      </div>
    </div>
  );
}
