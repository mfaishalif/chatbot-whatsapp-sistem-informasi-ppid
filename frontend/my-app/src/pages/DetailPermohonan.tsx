import { Separator } from "@/components/ui/separator"
import { MessageCircleQuestion, Download } from "lucide-react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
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
import { useEffect } from "react"
import { useOutletContext } from "react-router-dom"
import type { Permohonan } from "@/types/permohonan"

// Override disabled styling only for this component
const disabledFieldStyles = `
  .detail-permohonan input:disabled,
  .detail-permohonan textarea:disabled {
    opacity: 1 !important;
    color: rgb(23, 23, 23) !important;
    background-color: white !important;
    cursor: default;
  }
  
  .detail-permohonan input:disabled::placeholder {
    color: rgb(115, 115, 115) !important;
    opacity: 1 !important;
  }
  
  .detail-permohonan [role="radio"] {
    pointer-events: none !important;
  }
  
  .detail-permohonan label {
    cursor: default !important;
    pointer-events: none !important;
  }
`

const formSchema = z.object({
  nama: z.string(),
  nik: z.string(),
  alamat: z.string(),
  pekerjaan: z.string(),
  telepon: z.string(),
  email: z.string(),
  ktp: z.any().optional(),
  tor: z.any().optional(),
  rincianInformasi: z.string(),
  tujuanPenggunaan: z.string(),
  caraPeroleh: z.string(),
  caraSalinan: z.string(),
})

export default function DetailPermohonan() {
  const { permohonan } = useOutletContext<{ permohonan: Permohonan }>();

  const ktpBerkas = permohonan?.berkas?.find(b => b.jenis_berkas === 'ktp');
  const torBerkas = permohonan?.berkas?.find(b => b.jenis_berkas === 'tor');

  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {},
  });

  useEffect(() => {
    if (permohonan) {
      form.reset({
        nama: permohonan.nama_lengkap,
        nik: permohonan.nik,
        alamat: permohonan.alamat,
        pekerjaan: permohonan.pekerjaan,
        telepon: permohonan.no_telpon,
        email: permohonan.email,
        rincianInformasi: permohonan.rincian_informasi,
        tujuanPenggunaan: permohonan.tujuan_penggunaan,
        caraPeroleh: permohonan.cara_memperoleh,
        caraSalinan: permohonan.cara_mendapatkan_salinan,
      });
    }
  }, [permohonan, form]);

  // Helper component for required field label
  const RequiredLabel = ({ children }: { children: React.ReactNode }) => (
    <FormLabel>
      {children}<span style={{ color: '#F50000' }}>*</span>
    </FormLabel>
  );

  return (
    <main className="max-w-3xl mx-auto p-6 detail-permohonan">
      <style>{disabledFieldStyles}</style>
      <h1
        style={{
          fontFamily: "Inter",
          fontSize: "32px",
          fontWeight: 500,
          lineHeight: "150%",
          letterSpacing: "1.5%",
          color: "rgb(23, 23, 23)",
          marginBottom: "24px",
          textAlign: "start",
        }}
      >
        Form Permohonan Informasi
      </h1>
      <Form {...form}>
        <form className="space-y-6">
          <Separator />
          <h2
            className="text-start text-xl font-medium"
            style={{ fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%" }}
          >
            Data Pemohon
          </h2>

          {/* Name and NIK side by side */}
          <div className="grid grid-cols-2 gap-[29px]">
            <FormField
              control={form.control}
              name="nama"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Nama</RequiredLabel>
                  <FormControl>
                    <Input {...field} disabled readOnly className="bg-white text-neutral-900 cursor-default" />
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
                      disabled
                      readOnly
                      className="bg-white text-neutral-900 cursor-default"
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
                    className="resize-none h-[80px] bg-white text-neutral-900 cursor-default"
                    style={{ verticalAlign: 'top' }}
                    disabled
                    readOnly
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Pekerjaan and Telepon side by side */}
          <div className="grid grid-cols-2 gap-[29px]">
            <FormField
              control={form.control}
              name="pekerjaan"
              render={({ field }) => (
                <FormItem>
                  <RequiredLabel>Pekerjaan</RequiredLabel>
                  <FormControl>
                    <Input
                      {...field}
                      disabled
                      readOnly
                      className="bg-white text-neutral-900 cursor-default"
                    />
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
                      disabled
                      readOnly
                      className="bg-white text-neutral-900 cursor-default"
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
                  <Input
                    {...field}
                    type="email"
                    disabled
                    readOnly
                    className="bg-white text-neutral-900 cursor-default"
                  />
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
                  <div className="flex gap-2">
                    <div className="flex-1 px-3 py-2 border border-neutral-300 rounded-md bg-white text-neutral-700 text-sm h-10 flex items-center cursor-default">
                      {ktpBerkas ? ktpBerkas.nama_file_asli : "Tidak ada file"}
                    </div>
                    {ktpBerkas && (
                      <Button
                        type="button"
                        variant="outline"
                        className="h-10 px-4 border-neutral-300 text-neutral-700 hover:bg-neutral-50"
                        onClick={() => window.open(`/api/berkas/${ktpBerkas.id_berkas}/download`, '_blank')}
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Download
                      </Button>
                    )}
                  </div>
                </FormControl>
                <FormMessage />
                <span className="text-start text-neutral-500"
                  style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}
                >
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
                <FormLabel>Upload Kerangka Acuan Kerja (KAK) / Term of Reference (ToR) (Opsional)</FormLabel>
                <FormControl>
                  <div className="flex gap-2">
                    <div className="flex-1 px-3 py-2 border border-neutral-300 rounded-md bg-white text-neutral-700 text-sm h-10 flex items-center cursor-default">
                      {torBerkas ? torBerkas.nama_file_asli : "Tidak ada file"}
                    </div>
                    {torBerkas && (
                      <Button
                        type="button"
                        variant="outline"
                        className="h-10 px-4 border-neutral-300 text-neutral-700 hover:bg-neutral-50"
                        onClick={() => window.open(`/api/berkas/${torBerkas.id_berkas}/download`, '_blank')}
                      >
                        <Download className="w-4 h-4 mr-2" />
                        Download
                      </Button>
                    )}
                  </div>
                </FormControl>
                <FormMessage
                  className="text-start text-neutral-500"
                  style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}
                >
                  Format: PDF, DOC, DOCX, JPG, PNG. Maksimal 5MB.
                  <span className="text-blue-500 flex items-center gap-1 mt-1">
                    <MessageCircleQuestion className="w-6 h-6 flex-shrink-0 mt-[2px]" />
                    KAK/ToR membantu memperjelas permintaan informasi Anda
                  </span>
                </FormMessage>
              </FormItem>
            )}
          />

          <Separator />
          <h2
            className="text-start text-xl font-medium"
            style={{ fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%" }}
          >
            Rincian Permohonan
          </h2>

          <FormField
            control={form.control}
            name="rincianInformasi"
            render={({ field }) => (
              <FormItem>
                <RequiredLabel>Rincian Informasi</RequiredLabel>
                <FormControl>
                  <Textarea
                    {...field}
                    rows={3}
                    disabled
                    readOnly
                    className="bg-white text-neutral-900 cursor-default"
                  />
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
                  <Textarea
                    {...field}
                    rows={3}
                    disabled
                    readOnly
                    className="bg-white text-neutral-900 cursor-default"
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          <Separator />
          <h2
            className="text-start text-xl font-medium"
            style={{ fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%" }}
          >
            Cara Memperoleh Informasi
          </h2>

          <FormField
            control={form.control}
            name="caraPeroleh"
            render={({ field }) => (
              <FormItem>
                <RequiredLabel>Cara Memperoleh Informasi</RequiredLabel>
                <FormControl>
                  <RadioGroup value={field.value} className="flex flex-col">
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="tertulis" id={`${field.name}-tertulis`} />
                      <label htmlFor={`${field.name}-tertulis`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Melihat/membaca</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="lisan" id={`${field.name}-lisan`} />
                      <label htmlFor={`${field.name}-lisan`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Mendengarkan</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="salinan" id={`${field.name}-salinan`} />
                      <label htmlFor={`${field.name}-salinan`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Memperoleh salinan informasi</label>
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
                  <RadioGroup value={field.value} className="flex flex-col">
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="ambil" id={`${field.name}-ambil`} />
                      <label htmlFor={`${field.name}-ambil`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Mengambil langsung</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="kurir" id={`${field.name}-kurir`} />
                      <label htmlFor={`${field.name}-kurir`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Kurir</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="pos" id={`${field.name}-pos`} />
                      <label htmlFor={`${field.name}-pos`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Pos</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="faksimili" id={`${field.name}-faksimili`} />
                      <label htmlFor={`${field.name}-faksimili`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Faksimili</label>
                    </div>
                    <div className="flex items-center gap-3">
                      <RadioGroupItem value="email" id={`${field.name}-email`} />
                      <label htmlFor={`${field.name}-email`} className="select-none" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}>Email</label>
                    </div>
                  </RadioGroup>
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
        </form>
      </Form>
    </main>
  )
}
