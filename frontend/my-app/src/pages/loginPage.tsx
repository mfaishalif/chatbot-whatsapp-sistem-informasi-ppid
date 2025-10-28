import { Separator } from "@radix-ui/react-separator"
import logoPPID from "../assets/logo-PPID-bojonegoro.png"
import { Button } from "@/components/ui/button"
// using native inputs here so we can attach refs and key handlers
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
import { useNavigate } from "react-router-dom"

const loginSchema = z.object({
  username: z.string().min(1, "Username is required"),
  password: z.string().min(1, "Password is required"),
})

type LoginFormValues = z.infer<typeof loginSchema>

export default function LoginPage() {
  const [showPassword, setShowPassword] = useState(false)
  const [generalError, setGeneralError] = useState<string | null>(null)
  const navigate = useNavigate()

  const form = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      username: "",
      password: "",
    },
  })

  const onSubmit = (data: LoginFormValues) => {
    setGeneralError(null)

    // Check if fields are empty (zod will handle this, but show general error)
    if (!data.username || !data.password) {
      setGeneralError("Please fill in all fields")
      form.setValue("password", "")
      return
    }

    // Check credentials (prototype only, no actual backend)
    if (data.username !== "admin" || data.password !== "password") {
      setGeneralError("Invalid username or password")
      form.setValue("password", "")
      return
    }

    // Success (prototype - no actual login)
    console.log("Login successful (prototype - no data saved)", data)
    alert("Login successful (prototype - no data saved)")
    navigate("/KelolaInformasi")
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
          style={{lineHeight: "150%", letterSpacing: "0.5%", fontSize: "16px"}}
        >
          Welcome Back 
          <span 
            className="text-neutral-500 font-medium size-3.5"
          >
            <br />Login to Your Admin Account
          </span>
        </h1>

        {/* Login Form */}
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-7">
            {/* General Error Message */}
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
                      placeholder="Enter your username"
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
                        placeholder="Enter your password"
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
              Login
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
