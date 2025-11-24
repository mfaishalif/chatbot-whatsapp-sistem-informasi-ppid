import { useState } from 'react';
import { toast } from "sonner";
import { Check, ChevronsUpDown, Save } from 'lucide-react';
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

export default function TambahkanInformasi() {
  const [openKategori, setOpenKategori] = useState(false);
  const [formData, setFormData] = useState({
    namaInformasi: '',
    kategori: '',
    konten: '',
    penulis: '',
    tanggalTerbit: '',
    sumber: '',
    tags: '',
  });

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleCategoryChange = (value: string) => {
    setFormData((prev) => ({
      ...prev,
      kategori: value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid) {
      toast.error("Please fill all required fields.");
      return;
    }

    try {
      const response = await fetch(`${API_BASE_URL}/informasi`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (response.ok) {
        toast.success('Informasi berhasil ditambahkan!');
        setFormData({
          namaInformasi: '',
          kategori: '',
          konten: '',
          penulis: '',
          tanggalTerbit: '',
          sumber: '',
          tags: '',
        });
      } else {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Gagal menambahkan informasi.');
      }
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Terjadi kesalahan yang tidak diketahui.');
      console.error('Error submitting form:', error);
    }
  };

  // Check if all required fields are filled
  const isFormValid =
    formData.namaInformasi.trim() !== '' &&
    formData.kategori !== '' &&
    formData.konten.trim() !== '';

  return (
    <div className="flex flex-col gap-6 p-[25px]">
      {/* Header */}
      <header
        className="font-inter font-medium text-xl text-start"
        style={{
          fontSize: '20px',
          lineHeight: '150%',
          letterSpacing: '1.5%',
          color: 'rgb(0, 0, 0)', // neutral/900
        }}
      >
        Tambahkan Informasi Publik
      </header>

      {/* Form */}
      <form onSubmit={handleSubmit} className="flex flex-col gap-6">
        {/* Row 1: Nama Informasi & Kategori */}
        <div className="flex gap-7 w-full">
          {/* Nama Informasi */}
          <div className="flex flex-col gap-2 flex-1 min-w-[468px]">
            <Label className="flex items-center gap-1">
              <span
                className="font-inter font-medium"
                style={{
                  fontSize: '14px',
                  lineHeight: '150%',
                  letterSpacing: '1.5%',
                }}
              >
                Nama Informasi
              </span>
              <span className="text-red-500">*</span>
            </Label>
            <Input
              type="text"
              name="namaInformasi"
              value={formData.namaInformasi}
              onChange={handleInputChange}
              placeholder="Masukkan nama informasi"
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            />
          </div>

          {/* Kategori */}
          <div className="flex flex-col gap-2 w-[200px]">
            <Label className="flex items-center gap-1">
              <span
                className="font-inter font-medium"
                style={{
                  fontSize: '14px',
                  lineHeight: '150%',
                  letterSpacing: '1.5%',
                }}
              >
                Kategori
              </span>
              <span className="text-red-500">*</span>
            </Label>
            <Popover open={openKategori} onOpenChange={setOpenKategori}>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  role="combobox"
                  aria-expanded={openKategori}
                  className="justify-between font-inter font-medium"
                  style={{
                    fontSize: '14px',
                    lineHeight: '150%',
                    letterSpacing: '1.5%',
                  }}
                >
                  {formData.kategori
                    ? categories.find((cat) => cat.value === formData.kategori)?.label
                    : 'Pilih kategori...'}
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
                        <CommandItem
                          key={category.value}
                          value={category.value}
                          onSelect={(currentValue) => {
                            handleCategoryChange(currentValue === formData.kategori ? '' : currentValue);
                            setOpenKategori(false);
                          }}
                        >
                          {category.label}
                          <Check
                            className={cn(
                              'ml-auto',
                              formData.kategori === category.value ? 'opacity-100' : 'opacity-0'
                            )}
                          />
                        </CommandItem>
                      ))}
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
          </div>
        </div>

        {/* Row 2: Konten */}
        <div className="flex flex-col gap-2">
          <Label className="flex items-center gap-1">
            <span
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            >
              Konten
            </span>
            <span className="text-red-500">*</span>
          </Label>
          <Textarea
            name="konten"
            value={formData.konten}
            onChange={handleInputChange}
            placeholder="Masukkan konten informasi"
            className="font-inter font-medium resize-none"
            rows={3}
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
            }}
          />
        </div>

        {/* Row 3: Penulis & Tanggal Terbit */}
        <div className="flex gap-7 w-full">
          {/* Penulis */}
          <div className="flex flex-col gap-2 flex-1">
            <Label
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            >
              Penulis
            </Label>
            <Input
              type="text"
              name="penulis"
              value={formData.penulis}
              onChange={handleInputChange}
              placeholder="Masukkan nama penulis"
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            />
          </div>

          {/* Tanggal Terbit */}
          <div className="flex flex-col gap-2">
            <Label
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            >
              Tanggal Terbit
            </Label>
            <Input
              type="date"
              name="tanggalTerbit"
              value={formData.tanggalTerbit}
              onChange={handleInputChange}
              className="font-inter font-medium"
              style={{
                fontSize: '14px',
                lineHeight: '150%',
                letterSpacing: '1.5%',
              }}
            />
          </div>
        </div>

        {/* Row 4: Sumber */}
        <div className="flex flex-col gap-2">
          <Label
            className="font-inter font-medium"
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
            }}
          >
            Sumber
          </Label>
          <Input
            type="text"
            name="sumber"
            value={formData.sumber}
            onChange={handleInputChange}
            placeholder="Masukkan sumber informasi"
            className="font-inter font-medium"
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
            }}
          />
        </div>

        {/* Row 5: Tags */}
        <div className="flex flex-col gap-2">
          <Label
            className="font-inter font-medium"
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
            }}
          >
            Tags
          </Label>
          <Input
            type="text"
            name="tags"
            value={formData.tags}
            onChange={handleInputChange}
            placeholder="Masukkan tags"
            className="font-inter font-medium"
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
            }}
          />
          <p
            className="font-inter font-medium text-start"
            style={{
              fontSize: '14px',
              lineHeight: '150%',
              letterSpacing: '1.5%',
              color: 'rgb(155, 155, 155)', // neutral/500
            }}
          >
            Gunakan snake_case dan pisah dengan koma (,)
          </p>
        </div>
        {/* Save Button Section (Moved inside form) */}
        <div className="flex flex-col gap-6">
          <Button
            type="submit"
            disabled={!isFormValid}
            className="w-full h-10 font-inter font-medium flex items-center justify-center gap-2"
            style={{
              backgroundColor: isFormValid ? 'rgb(0, 0, 0)' : 'rgb(155, 155, 155)',
              color: 'white',
            }}
          >
            <Save size={24} />
            <span>Simpan</span>
          </Button>
        </div>
      </form>
    </div>
  );
}
