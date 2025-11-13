import { useState } from 'react';
import { Check, ChevronsUpDown, Save, ArrowLeft, Trash2 } from 'lucide-react';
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

// Template content for static data
const templateData = {
  namaInformasi: 'COVID-19 Update - Kabupaten Bojonegoro',
  kategori: 'covid-19',
  konten: 'Update terkini mengenai situasi COVID-19 di Kabupaten Bojonegoro per tanggal hari ini. Silakan mengikuti protokol kesehatan yang berlaku dan dapatkan informasi lebih lanjut melalui saluran resmi Pemerintah Kabupaten Bojonegoro.',
  penulis: 'Dinas Kesehatan Kabupaten Bojonegoro',
  tanggalTerbit: '2025-11-13',
  sumber: 'https://example.com/covid-updates',
  tags: 'covid_19, kesehatan, update_pemerintah',
};

export default function DetailInformasi() {
  const [openKategori, setOpenKategori] = useState(false);
  const [formData, setFormData] = useState(templateData);
  const [isEdited, setIsEdited] = useState(false);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Check if data has been edited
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
    // Navigate back to previous page or pop back
    window.history.back();
  };

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    
    // Backend: Send updated formData to API endpoint
    // formData contains:
    //   - namaInformasi (string, required)
    //   - kategori (string, required)
    //   - konten (string, required, multi-line textarea)
    //   - penulis (string, optional)
    //   - tanggalTerbit (date string YYYY-MM-DD, optional)
    //   - sumber (string, optional - source/reference of the information)
    //   - tags (string, optional - snake_case format separated by commas)
    // Example: PUT /api/informasi/{id} with updated formData payload
    console.log('Updated Form Data:', formData);
  };

  const handleDelete = () => {
    // Backend: Send delete request to API endpoint
    // Example: DELETE /api/informasi/{id}
    // After successful deletion, navigate back to DaftarInformasi page
    console.log('Delete information with ID');
  };

  // Check if all required fields are filled
  const isFormValid =
    formData.namaInformasi.trim() !== '' &&
    formData.kategori !== '' &&
    formData.konten.trim() !== '';

  return (
    <div className="flex flex-col gap-6 p-[25px]">
      {/* Back Button */}
      <Button
        onClick={handleBack}
        variant="outline"
        className="w-fit h-fit items-start px-4 py-2 gap-2 bg-neutral-100 text-neutral-900 border-none hover:bg-neutral-200"
      >
        <ArrowLeft className="h-6 w-6" />
        <span className="font-inter font-medium text-sm">Previous</span>
      </Button>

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
        Detail Informasi Publik
      </header>

      {/* Form */}
      <form onSubmit={handleSave} className="flex flex-col gap-6">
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
      </form>

      {/* Action Buttons Section */}
      <div className="flex gap-2">
        {/* Save Button */}
        <Button
          onClick={handleSave}
          disabled={!isFormValid || !isEdited}
          className="flex-1 h-10 font-inter font-medium flex items-center justify-center gap-2"
          style={{
            backgroundColor: isFormValid && isEdited ? 'rgb(34, 197, 94)' : 'rgb(155, 155, 155)', // green/500 or gray/500
            color: 'white',
          }}
        >
          <Save size={24} />
          <span>Simpan</span>
        </Button>

        {/* Delete Button */}
        <Button
          onClick={handleDelete}
          className="flex-1 h-10 font-inter font-medium flex items-center justify-center gap-2 bg-red-500 text-white hover:bg-red-600"
        >
          {/* Backend: Send delete request to API endpoint to remove the information */}
          {/* Example: DELETE /api/informasi/{id} */}
          {/* After successful deletion, navigate back to DaftarInformasi page */}
          <Trash2 size={24} />
          <span>Hapus</span>
        </Button>
      </div>
    </div>
  );
}
