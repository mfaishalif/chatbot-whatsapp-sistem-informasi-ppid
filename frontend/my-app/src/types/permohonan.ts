/**
 * File: frontend/my-app/src/types/permohonan.ts
 * Deskripsi: Definisi tipe data untuk entitas Permohonan dan Berkas.
 */
export type Permohonan = {
  id_permohonan: number;
  nama_lengkap: string;
  nik: string;
  alamat: string;
  pekerjaan: string;
  no_telpon: string;
  email: string;
  rincian_informasi: string;
  tujuan_penggunaan: string;
  cara_memperoleh: string;
  cara_mendapatkan_salinan: string;
  status_permohonan: string;
  created_at: string;
  updated_at: string;
  durasi: string;
  berkas: Berkas[];
};

export type Berkas = {
  id_berkas: number;
  jenis_berkas: string;
  nama_file_asli: string;
  tipe_mime: string;
  ukuran_file: number;
};
