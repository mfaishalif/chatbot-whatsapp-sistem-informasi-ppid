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

const formSchema = z.object({
  nama: z.string().min(1, "Nama wajib diisi"),
  nik: z.string().min(6, "NIK minimal 6 digit"),
  alamat: z.string().min(1, "Alamat wajib diisi"),
  pekerjaan: z.string().min(1, "Pekerjaan wajib diisi"),
  telepon: z.string().min(1, "No. telepon wajib diisi"),
  email: z.string().email("Format email tidak valid"),
  ktp: z.any().refine((file) => file?.length === 1, "Upload KTP wajib"),
  tor: z.any().optional(),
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

  const onSubmit = (data: z.infer<typeof formSchema>) => {
    console.log(data)
    alert("Form submitted! Check console for data")
  }

  // Helper component for required field label
  const RequiredLabel = ({ children }: { children: React.ReactNode }) => (
    <FormLabel>
      {children}<span style={{ color: '#F50000' }}>*</span>
    </FormLabel>
  );

  return (
    <main className="max-w-3xl mx-auto p-6">
      <h1 className="text-2xl font-semibold mb-6 text-start">Form Permohonan Informasi</h1>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
          <Separator />
          <h2 
          className="text-start text-xl font-medium" 
          style= {{fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%"}}
          >Data Pemohon</h2>

          {/* Name and NIK side by side */}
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

          {/* Pekerjaan and Telepon side by side */}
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
                    accept="image/*,application/pdf"
                    onChange={e => field.onChange(e.target.files)}
                  />
                </FormControl>
                <FormMessage />
                <span className="text-start text-neutral-500" 
                style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}
                >Format: PDF, JPG, PNG. Maksimal 2MB.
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
                  <Input 
                    type="file"
                    accept="application/pdf,application/msword"
                    onChange={e => field.onChange(e.target.files)}
                  />
                </FormControl>
                <FormMessage 
                className="text-start text-neutral-500" 
                style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}
                >Format: PDF, DOC, DOCX, JPG, PNG. Maksimal 5MB.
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
          style= {{fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%"}}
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
          className="text-start text-xl font-medium" 
          style= {{fontFamily: "Inter", lineHeight: "150%", letterSpacing: "1.5%"}}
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
                  <RadioGroup onValueChange={field.onChange} value={field.value} className="flex flex-col">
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

          <Separator />
          <Button type="submit" className="w-full p-4 bg-blue-500 text-white" style={{ fontFamily: "Inter", fontSize: "14px", fontWeight: 400, lineHeight: "150%", letterSpacing: "0.5%" }}><Send className="w-6 h-6"/>Kirim Permohonan</Button>
        </form>
      </Form>
    </main>
  )
}