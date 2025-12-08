/**
 * File: frontend/my-app/src/pages/loginPage.tsx
 * Deskripsi: Halaman login untuk administrator.
 */
import { Separator } from "@radix-ui/react-separator"
import logoPPID from "../assets/logo-PPID-bojonegoro.png"
import { Button } from "@/components/ui/button"
// menggunakan input native di sini agar bisa melampirkan ref dan key handler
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
import { Eye } from "lucide-react"
import { useState, useRef } from "react"
import { useNavigate, useLocation } from "react-router-dom"
import { useAuth } from "@/contexts/AuthContext"

const loginSchema = z.object({
  username: z.string().min(1, "Username wajib diisi"),
  password: z.string().min(1, "Password wajib diisi"),
})

type LoginFormValues = z.infer<typeof loginSchema>

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false)
  const [generalError, setGeneralError] = useState<string | null>(null)
  const navigate = useNavigate()
  const location = useLocation()
  const { login } = useAuth()

  // Dapatkan halaman yang ingin dikunjungi, atau default ke /beranda
  const from = location.state?.from?.pathname || "/beranda"

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      username: "",
      password: "",
    },
  })

  const onSubmit = async (data: LoginFormValues) => {
    setGeneralError(null)

    try {
      const response = await fetch("/api/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(data),
      });

      if (response.ok) {
        console.log("Login berhasil");

        // Gunakan AuthContext untuk mengatur state global (token sekarang ada di cookie)
        login("cookie-token");

        // Redirect ke halaman yang dituju
        navigate(from, { replace: true });
      } else {
        const errorData = await response.json();
        setGeneralError(errorData.detail || "Terjadi kesalahan yang tidak diketahui");
        form.setValue("password", "");
      }
    } catch (error) {
      setGeneralError("Gagal terhubung ke server. Silakan coba lagi nanti.");
      console.error("Error login:", error);
    }
  }

  const usernameRef = useRef<HTMLInputElement | null>(null)
  const passwordRef = useRef<HTMLInputElement | null>(null)

  const handleEnterOnUsername = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key !== "Enter") return
    e.preventDefault()
    const pwd = form.getValues("password")
    if (!pwd) {
      passwordRef.current?.focus()
    } else {
      form.handleSubmit(onSubmit)()
    }
  }

  const handleEnterOnPassword = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key !== "Enter") return
    e.preventDefault()
    const user = form.getValues("username")
    if (!user) {
      usernameRef.current?.focus()
    } else {
      form.handleSubmit(onSubmit)()
    }
  }

  return (
    <div className="min-w-[800px] min-h-[449px] flex flex-row rounded-lg bg-white shadow-md">
      <div className="min-w-[399px] min-h-[440px] p-6 gap-[53px] flex flex-col">
        <h1
          className="text-neutral-900 font-semibold text-start"
          style={{ lineHeight: "150%", letterSpacing: "0.5%", fontSize: "16px" }}
        >
          Selamat Datang Kembali
          <span
            className="text-neutral-500 font-medium size-3.5"
          >
            <br />Masuk ke Akun Admin Anda
          </span>
        </h1>

        {/* Form Login */}
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-7">
            {/* Pesan Error Umum */}
            {generalError && (
              <div className="p-3 bg-red-50 border border-red-200 rounded text-red-700 text-sm">
                {generalError}
              </div>
            )}

            <FormField
              control={form.control}
              name="username"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="font-medium">Username</FormLabel>
                  <FormControl>
                    <input
                      {...field}
                      ref={(e) => {
                        field.ref(e)
                        usernameRef.current = e
                      }}
                      autoComplete="off"
                      placeholder="Masukkan username Anda"
                      onKeyDown={handleEnterOnUsername}
                      className="file:text-foreground placeholder:text-muted-foreground selection:bg-primary selection:text-primary-foreground dark:bg-input/30 border-input flex h-9 w-full min-w-0 rounded-md border bg-transparent px-3 py-1 text-base shadow-xs transition-[color,box-shadow] outline-none file:inline-flex file:h-7 file:border-0 file:bg-transparent file:text-sm file:font-medium disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 md:text-sm focus-visible:border-ring focus-visible:ring-ring/50 focus-visible:ring-[3px] aria-invalid:ring-destructive/20 dark:aria-invalid:ring-destructive/40 aria-invalid:border-destructive"
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="password"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="font-medium">Password</FormLabel>
                  <FormControl>
                    <div className="relative">
                      <input
                        {...field}
                        ref={(e) => {
                          field.ref(e)
                          passwordRef.current = e
                        }}
                        onKeyDown={handleEnterOnPassword}
                        type={showPassword ? "text" : "password"}
                        autoComplete="off"
                        placeholder="Masukkan password Anda"
                        className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 pr-10"
                      />
                      <button
                        type="button"
                        onMouseDown={() => setShowPassword(true)}
                        onMouseUp={() => setShowPassword(false)}
                        onMouseLeave={() => setShowPassword(false)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-500 hover:text-neutral-700"
                      >
                        <Eye className="w-4 h-4" />
                      </button>
                    </div>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />

            <Button
              type="submit"
              className="w-full bg-neutral-900 text-white hover:bg-neutral-800 font-medium"
            >
              Masuk
            </Button>
          </form>
        </Form>
      </div>

      <Separator orientation="vertical" className="h-[449px] w-[2px] bg-neutral-200" />

      <div className="min-w-[399px] min-h-[440px] flex flex-col justify-center items-center">
        <img src={logoPPID} alt="Logo PPID" className="mb-4" style={{ height: "100%", width: "100%", objectFit: "cover", objectPosition: "center" }} />
      </div>
    </div>
  )
}
