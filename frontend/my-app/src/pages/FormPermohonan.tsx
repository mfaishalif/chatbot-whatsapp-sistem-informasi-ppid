/**
 * File: frontend/my-app/src/pages/FormPermohonan.tsx
 * Deskripsi: Halaman formulir untuk mengajukan permohonan informasi publik baru.
 */
import { toast } from "sonner";
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
import * as z from "zod"
import { Separator } from "@/components/ui/separator"
import { MessageCircleQuestion, Send } from "lucide-react"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { useState } from "react"

const formSchema = z.object({
  nama: z.string().min(1, "Nama wajib diisi"),
  nik: z.string().min(16, "NIK minimal 16 digit"),
  alamat: z.string().min(1, "Alamat wajib diisi"),
  pekerjaan: z.string().min(1, "Pekerjaan wajib diisi"),
  telepon: z.string().min(1, "No. telepon wajib diisi"),
  email: z.string().email("Format email tidak valid"),
  ktp: z.any()
    .refine((file) => file?.length === 1, "Upload KTP wajib")
    .refine((file) => file?.[0]?.size <= 2 * 1024 * 1024, "Ukuran KTP maksimal 2MB"),
  tor: z.any()
    .optional()
    .refine((file) => {
      if (!file || file.length === 0) return true;
      return file[0].size <= 5 * 1024 * 1024;
    }, "Ukuran ToR maksimal 5MB"),
  rincianInformasi: z.string().min(1, "Rincian informasi wajib"),
  tujuanPenggunaan: z.string().min(1, "Tujuan penggunaan wajib"),
  caraPeroleh: z.string().min(1, "Pilih cara memperoleh informasi"),
  caraSalinan: z.string().min(1, "Pilih cara mendapatkan salinan informasi"),
})

export default function FormPermohonan() {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      nama: "",
      nik: "",
      alamat: "",
      pekerjaan: "",
      telepon: "",
      email: "",
      rincianInformasi: "",
      tujuanPenggunaan: "",
      caraPeroleh: "",
      caraSalinan: "",
    },
  })

  const [ticketNumber, setTicketNumber] = useState<string | null>(null);

  const onSubmit = async (data: z.infer<typeof formSchema>) => {
    const formData = new FormData();
    formData.append("nama_lengkap", data.nama);
    formData.append("nik", data.nik);
    formData.append("alamat", data.alamat);
    formData.append("pekerjaan", data.pekerjaan);
    formData.append("no_telpon", data.telepon);
    formData.append("email", data.email);
    formData.append("rincian_informasi", data.rincianInformasi);
    formData.append("tujuan_penggunaan", data.tujuanPenggunaan);
    formData.append("cara_memperoleh", data.caraPeroleh);
    formData.append("cara_mendapatkan_salinan", data.caraSalinan);

    if (data.ktp && data.ktp.length > 0) {
      formData.append("ktp", data.ktp[0]);
    }
    if (data.tor && data.tor.length > 0) {
      formData.append("tor", data.tor[0]);
    }

    try {
      const response = await fetch("/api/permohonan", {
        method: "POST",
        body: formData,
      });

      if (response.ok) {
        const result = await response.json();
        // Construct ticket number based on ID (matching backend format)
        // Format: 0{id}/PPID/VI/2025
        // Note: Month/Year should ideally come from backend, but replicating current logic for consistency
        const generatedTicket = `0${result.id_permohonan}/PPID/VI/2025`;

        setTicketNumber(generatedTicket);
        toast.success("Formulir berhasil dikirim!");
        form.reset();
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else {
        const errorData = await response.json();
        toast.error(`Pengiriman formulir gagal: ${errorData.detail || response.statusText}`);
      }
    } catch (error) {
      console.error("Error submitting form:", error);
      toast.error("Terjadi kesalahan saat mengirim formulir.");
    }
  }

  // Komponen pembantu untuk label field wajib
  const RequiredLabel = ({ children }: { children: React.ReactNode }) => (
    <FormLabel className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">
      {children}<span style={{ color: '#F50000' }}>*</span>
    </FormLabel>
  );

  return (
    <main className="max-w-3xl mx-auto p-6">
      <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900 mb-6 text-start">Form Permohonan Informasi</h1>

      {ticketNumber ? (
        <div className="bg-green-50 border border-green-200 rounded-lg p-8 text-center space-y-4">
          <div className="mx-auto w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mb-4">
            <Send className="w-8 h-8 text-green-600" />
          </div>
          <h2 className="text-2xl font-bold text-green-800">Permohonan Berhasil Dikirim!</h2>
          <p className="text-green-700">
            Terima kasih telah mengajukan permohonan informasi.
            Silakan simpan nomor tiket Anda untuk pengecekan status berkala.
          </p>

          <div className="bg-white p-4 rounded border border-green-200 inline-block mt-4 mb-6">
            <p className="text-sm text-neutral-500 uppercase tracking-wider">Nomor Tiket Anda</p>
            <p className="text-3xl font-mono font-bold text-neutral-900 mt-1">{ticketNumber}</p>
          </div>

          <div className="pt-4">
            <Button
              onClick={() => setTicketNumber(null)}
              className="bg-green-600 hover:bg-green-700 text-white"
            >
              Buat Permohonan Baru
            </Button>
          </div>
        </div>
      ) : (
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
            <Separator />
            <h2
              className="text-start font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900"
            >Data Pemohon</h2>

            {/* Nama dan NIK berdampingan */}
            <div className="grid grid-cols-2 gap-[29px]">
              <FormField
                control={form.control}
                name="nama"
                render={({ field }) => (
                  <FormItem>
                    <RequiredLabel>Nama</RequiredLabel>
                    <FormControl>
                      <Input {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="nik"
                render={({ field }) => (
                  <FormItem>
                    <RequiredLabel>NIK</RequiredLabel>
                    <FormControl>
                      <Input
                        {...field}
                        inputMode="numeric"
                        onChange={e => {
                          const value = e.target.value.replace(/\D/g, '')
                          field.onChange(value)
                        }}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="alamat"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Alamat</RequiredLabel>
                  <FormControl>
                    <Textarea
                      {...field}
                      className="resize-none h-[80px]"
                      style={{ verticalAlign: 'top' }}
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            {/* Pekerjaan dan Telepon berdampingan */}
            <div className="grid grid-cols-2 gap-[29px]">
              <FormField
                control={form.control}
                name="pekerjaan"
                render={({ field }) => (
                  <FormItem>
                    <RequiredLabel>Pekerjaan</RequiredLabel>
                    <FormControl>
                      <Input {...field} />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="telepon"
                render={({ field }) => (
                  <FormItem>
                    <RequiredLabel>No. Telepon</RequiredLabel>
                    <FormControl>
                      <Input
                        {...field}
                        inputMode="numeric"
                        onChange={e => {
                          const value = e.target.value.replace(/\D/g, '')
                          field.onChange(value)
                        }}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />
            </div>

            <FormField
              control={form.control}
              name="email"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Email</RequiredLabel>
                  <FormControl>
                    <Input {...field} type="email" />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="ktp"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Upload KTP / Identitas</RequiredLabel>
                  <FormControl>
                    <Input
                      type="file"
                      accept="image/jpeg,image/png,application/pdf"
                      onChange={e => field.onChange(e.target.files)}
                    />
                  </FormControl>
                  <FormMessage />
                  <span className="text-start text-neutral-500 font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%]">
                    Format: PDF, JPG, PNG. Maksimal 2MB.
                  </span>
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="tor"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Upload Kerangka Acuan Kerja (KAK) / Term of Reference (ToR) (Opsional)</FormLabel>
                  <FormControl>
                    <Input
                      type="file"
                      accept="application/pdf,application/msword, image/png, image/jpeg"
                      onChange={e => field.onChange(e.target.files)}
                    />
                  </FormControl>
                  <FormMessage />
                  <div
                    className="text-start text-neutral-500 font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%]"
                  >Format: PDF, DOC, DOCX, JPG, PNG. Maksimal 5MB.
                    <span className="text-blue-500 flex items-center gap-1 mt-1">
                      <MessageCircleQuestion className="w-6 h-6 flex-shrink-0 mt-[2px]" />
                      KAK/ToR membantu memperjelas permintaan informasi Anda
                    </span>
                  </div>
                </FormItem>
              )}
            />

            <Separator />
            <h2
              className="text-start font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900"
            >Rincian Permohonan</h2>

            <FormField
              control={form.control}
              name="rincianInformasi"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Rincian Informasi</RequiredLabel>
                  <FormControl>
                    <Textarea {...field} rows={3} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="tujuanPenggunaan"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Tujuan Penggunaan Informasi</RequiredLabel>
                  <FormControl>
                    <Textarea {...field} rows={3} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <Separator />
            <h2
              className="text-start font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900"
            >Cara Memperoleh Informasi</h2>

            <FormField
              control={form.control}
              name="caraPeroleh"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Cara Memperoleh Informasi</RequiredLabel>
                  <FormControl>
                    <RadioGroup onValueChange={field.onChange} value={field.value} className="flex flex-col">
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="tertulis" id={`${field.name}-tertulis`} />
                        <label htmlFor={`${field.name}-tertulis`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Melihat/membaca</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="lisan" id={`${field.name}-lisan`} />
                        <label htmlFor={`${field.name}-lisan`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Mendengarkan</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="salinan" id={`${field.name}-salinan`} />
                        <label htmlFor={`${field.name}-salinan`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Memperoleh salinan informasi</label>
                      </div>
                    </RadioGroup>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="caraSalinan"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Cara Mendapatkan Salinan Informasi</RequiredLabel>
                  <FormControl>
                    <RadioGroup onValueChange={field.onChange} value={field.value} className="flex flex-col">
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="ambil" id={`${field.name}-ambil`} />
                        <label htmlFor={`${field.name}-ambil`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Mengambil langsung</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="kurir" id={`${field.name}-kurir`} />
                        <label htmlFor={`${field.name}-kurir`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Kurir</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="pos" id={`${field.name}-pos`} />
                        <label htmlFor={`${field.name}-pos`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Pos</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="faksimili" id={`${field.name}-faksimili`} />
                        <label htmlFor={`${field.name}-faksimili`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Faksimili</label>
                      </div>
                      <div className="flex items-center gap-3">
                        <RadioGroupItem value="email" id={`${field.name}-email`} />
                        <label htmlFor={`${field.name}-email`} className="select-none font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">Email</label>
                      </div>
                    </RadioGroup>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <Separator />
            <Button type="submit" className="w-full p-4 bg-blue-500 text-white font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%]"><Send className="w-6 h-6" />Kirim Permohonan</Button>
          </form>
        </Form>
      )}
    </main>
  )
}
