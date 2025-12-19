/**
 * File: frontend/my-app/src/pages/TambahkanInformasi.tsx
 * Deskripsi: Halaman untuk menambahkan informasi publik baru secara manual ke dalam sistem.
 */
import { useState } from 'react';
import { toast } from "sonner";
import { Save } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';


import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

const API_BASE_URL = "/api";



export default function TambahkanInformasi() {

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



  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid) {
      toast.error("Silakan isi semua kolom yang wajib diisi.");
      return;
    }

    try {
      const payload = {
        ...formData,
        tanggalTerbit: formData.tanggalTerbit || null, // Convert empty string to null
      };

      const response = await fetch(`${API_BASE_URL}/informasi`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      console.log('Response status:', response.status); // DEBUG LOG
      if (response.ok) {
        console.log('Toast success triggering...'); // DEBUG LOG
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

  // Periksa apakah semua kolom yang wajib diisi sudah terisi
  const isFormValid =
    formData.namaInformasi.trim() !== '' &&
    formData.kategori !== '' &&
    formData.konten.trim() !== '';

  return (
    <div className="flex flex-col gap-6 p-[25px] min-h-screen w-full">
      <Card>
        <CardHeader>
          <CardTitle className="font-inter font-medium text-xl text-start">
            Tambahkan Informasi Publik
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="flex flex-col gap-6">
            {/* Baris 1: Nama Informasi & Kategori */}
            <div className="flex gap-7 w-full">
              {/* Nama Informasi */}
              <div className="flex flex-col gap-2 flex-1 min-w-0">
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
                <Input
                  type="text"
                  name="kategori"
                  value={formData.kategori}
                  onChange={handleInputChange}
                  placeholder="Masukkan kategori"
                  className="font-inter font-medium"
                  style={{
                    fontSize: '14px',
                    lineHeight: '150%',
                    letterSpacing: '1.5%',
                  }}
                />
              </div>
            </div>

            {/* Baris 2: Konten */}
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

            {/* Baris 3: Penulis & Tanggal Terbit */}
            <div className="flex gap-7 w-full">
              {/* Penulis */}
              <div className="flex flex-col gap-2 flex-1 min-w-0">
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

            {/* Baris 4: Sumber */}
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

            {/* Baris 5: Tags */}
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
            {/* Bagian Tombol Simpan (Dipindahkan ke dalam form) */}
            <div className="flex flex-col gap-6">
              <Button
                type="submit"
                // disabled={!isFormValid} // Allow click to show validation toast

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
        </CardContent>
      </Card>
    </div>
  );
}
