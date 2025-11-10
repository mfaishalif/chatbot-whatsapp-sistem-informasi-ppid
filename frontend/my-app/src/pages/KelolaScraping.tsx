import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select"
import { Check, Terminal, Loader2, Trash2 } from "lucide-react"
import { Checkbox } from "@/components/ui/checkbox"

const API_BASE_URL = "http://localhost:8000/api"

const INTERVALS = [
  { value: "daily", label: "Setiap Hari" },
  { value: "weekly", label: "Setiap Minggu" },
  { value: "monthly", label: "Setiap Bulan" },
  { value: "semester", label: "Setiap Semester" },
]

const CATEGORIES = [
  "Berita Serta Merta",
  "Covid-19",
  "Berita Uncategorized",
  "Profil",
  "Informasi Dikecualikan",
  "Hak Pemohon Informasi",
  "Form Permohonan Informasi",
  "Form Keberatan",
]

export default function KelolaScraping() {
  const [interval, setInterval] = useState<string | undefined>(undefined)
  const [isSaving, setIsSaving] = useState(false)
  const [isScraping, setIsScraping] = useState(false)
  const [nextRunTime, setNextRunTime] = useState<string | null>(null)

  const [selectedCategories, setSelectedCategories] = useState<Set<string>>(new Set())
  const [accessedCategories, setAccessedCategories] = useState<string[]>([])

  const anyCategorySelected = selectedCategories.size > 0

  // Fetch schedule status on component mount
  useEffect(() => {
    const fetchSchedule = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/scraping/schedule`)
        if (response.ok) {
          const data = await response.json()
          if (data.next_run) {
            setNextRunTime(new Date(data.next_run).toLocaleString("id-ID"))
          }
        }
      } catch (error) {
        console.error("Failed to fetch schedule:", error)
      }
    }
    fetchSchedule()
  }, [])

  const handleSave = async () => {
    if (!interval) return
    setIsSaving(true)
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/schedule`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ interval }),
      })
      const data = await response.json()
      if (response.ok) {
        alert(`Jadwal berhasil diatur untuk setiap ${interval}.`)
        setNextRunTime(new Date(data.next_run).toLocaleString("id-ID"))
      } else {
        throw new Error(data.detail || "Failed to save schedule")
      }
    } catch (error) {
      console.error(error)
      alert(error.message)
    } finally {
      setIsSaving(false)
    }
  }

  const handleDeleteSchedule = async () => {
    if (!window.confirm("Apakah Anda yakin ingin membatalkan jadwal scraping otomatis?")) return

    try {
      const response = await fetch(`${API_BASE_URL}/scraping/schedule`, {
        method: "DELETE",
      })
      const data = await response.json()
      if (response.ok) {
        alert(data.message)
        setNextRunTime(null)
        setInterval(undefined) // Reset select
      } else {
        throw new Error(data.detail || "Failed to delete schedule")
      }
    } catch (error) {
      console.error(error)
      alert(error.message)
    }
  }

  const handleRun = async () => {
    if (!anyCategorySelected) return
    setIsScraping(true)
    const currentCategories = Array.from(selectedCategories)
    try {
      const response = await fetch(`${API_BASE_URL}/scraping/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ categories: currentCategories }),
      })
      if (response.status === 202) {
        alert("Proses scraping berhasil dimulai di background!")
        setAccessedCategories((prev) => Array.from(new Set([...prev, ...currentCategories])))
      } else {
        const errorData = await response.json()
        alert(`Gagal memulai scraping: ${errorData.detail || response.statusText}`)
      }
    } catch (error) {
      console.error("Error calling scraping API:", error)
      alert("Terjadi kesalahan saat menghubungi server.")
    } finally {
      setIsScraping(false)
      setSelectedCategories(new Set())
    }
  }

  return (
    <div className="flex flex-col p-[25px] text-start">
      <div className="flex flex-col gap-[24px] items-start text-start">
        <div>
          <h1 className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900">
            Otomatisasi Perbaruan KnowledgeBase
          </h1>
        </div>

        <div className="flex flex-col gap-[10px] w-full">
          <div>
            <div className="font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900">
              Perbaruan Terjadwal Selanjutnya
            </div>
            <span className="block font-geist font-medium text-[14px] leading-[150%] tracking-[1.5%] text-black">
              {nextRunTime || "Tidak ada jadwal aktif"}
            </span>
          </div>

          <div className="flex flex-col gap-[10px]">
            <div className="font-inter font-semibold text-[14px] leading-[20px]">
              Keseringan Perbaruan Otomatis
            </div>
            <div className="flex items-center gap-3">
              <Select value={interval} onValueChange={setInterval}>
                <SelectTrigger aria-label="Pilih Interval Waktu" className="w-[350px] h-[36px]">
                  <SelectValue placeholder="Pilih Interval Waktu" />
                </SelectTrigger>
                <SelectContent>
                  {INTERVALS.map((it) => (
                    <SelectItem key={it.value} value={it.value}>{it.label}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button disabled={!interval || isSaving} onClick={handleSave} className="h-[36px]">
                {isSaving ? <Loader2 className="animate-spin"/> : "Simpan Pilihan"}
              </Button>
              {nextRunTime && (
                <Button variant="outline" size="icon" onClick={handleDeleteSchedule} className="h-[36px] w-[36px]">
                  <Trash2 className="text-red-600"/>
                </Button>
              )}
            </div>
          </div>
        </div>

        <div className="flex flex-col gap-[10px] w-full">
          <div className="font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900">
            Perbarui Manual
          </div>
          <div className="flex flex-col gap-2">
            <div className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">
              Pilih Kategori untuk di-Scrape
            </div>
            <div className="grid grid-cols-1 gap-2">
              {CATEGORIES.map((c) => {
                const checked = selectedCategories.has(c)
                const accessed = accessedCategories.includes(c)
                return (
                  <label key={c} className="flex items-center gap-3">
                    <Checkbox
                      checked={checked}
                      onCheckedChange={(v) => {
                        const isChecked = v === true
                        setSelectedCategories((prev) => {
                          const next = new Set(prev)
                          if (isChecked) next.add(c)
                          else next.delete(c)
                          return next
                        })
                      }}
                      className="size-4"
                    />
                    <span className="font-geist font-regular text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">
                      {c}
                    </span>
                    {accessed && <Check className="text-green-600 size-4" style={{ marginLeft: 6 }} />}
                  </label>
                )
              })}
            </div>
          </div>
        </div>

        <div>
          <Button
            onClick={handleRun}
            disabled={!anyCategorySelected || isScraping}
            className="bg-black text-white w-[125px] h-[39px] flex items-center justify-start gap-3 pl-3"
          >
            {isScraping ? (
              <Loader2 className="size-6 text-white animate-spin" />
            ) : (
              <Terminal className="size-6 text-white" />
            )}
            <span className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-white">
              {isScraping ? "..." : "Jalankan"}
            </span>
          </Button>
        </div>
      </div>
    </div>
  )
}
