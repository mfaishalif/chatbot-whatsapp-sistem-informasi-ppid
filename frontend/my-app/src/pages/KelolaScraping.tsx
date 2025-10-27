import { useState } from "react"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select"
import { Check, Terminal } from "lucide-react"
import { Checkbox } from "@/components/ui/checkbox"

const INTERVALS = [
  { value: "daily", label: "Setiap Hari" },
  { value: "weekly", label: "Setiap Minggu" },
  { value: "monthly", label: "Setiap Bulan" },
  { value: "semester", label: "Setiap Semester" },
]

const CATEGORIES = [
  "Berkala",
  "Setiap Saat",
  "Berita Serta Merta",
  "Covid-19",
  "Profil",
  "Regulasi",
  "Layanan",
  "Daftar Informasi Publik",
]

export default function KelolaScraping() {
  const [interval, setInterval] = useState<string | undefined>(undefined)
  const [saved, setSaved] = useState(false)
  const [savedValue, setSavedValue] = useState<string | undefined>(undefined)

  const [selectedCategories, setSelectedCategories] = useState<
    Set<string>
  >(new Set())

  // accessed categories after pressing Run (session-only)
  // store accessed categories as an array so React state updates are straightforward
  const [accessedCategories, setAccessedCategories] = useState<string[]>([])

  const anyCategorySelected = selectedCategories.size > 0

 

  const handleSave = () => {
    if (!interval) return
    setSaved(true)
    setSavedValue(interval)
  }

  const handleIntervalChange = (value?: string) => {
    setInterval(value)
    // if user changes after save, re-enable save
    if (saved && value !== savedValue) setSaved(false)
  }

  const handleRun = () => {
    if (!anyCategorySelected) return
    // capture current selections into an array and store as plain array state
    const current = Array.from(selectedCategories)
    // merge previous accessed categories with current selections so checks accumulate
    setAccessedCategories((prev) => Array.from(new Set([...prev, ...current])))
    // reset the checkbox selections after running (session-only)
    setSelectedCategories(new Set())
  }

  return (
    <div className="flex flex-col p-[25px] text-start">
      <div className="flex flex-col gap-[24px] items-start text-start">
        {/* First div: header */}
        <div>
          <h1
            className="font-inter font-medium text-[32px] leading-[150%] tracking-[1.5%] text-neutral-900"
          >
            Otomatisasi Perbaruan KnowledgeBase
          </h1>
        </div>

        {/* Second div */}
        <div className="flex flex-col gap-[10px] w-full">
          <div>
            <div className="font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900">
              Perbaruan Terjadwal Selanjutnya
            </div>
            <span className="block font-geist font-medium text-[14px] leading-[150%] tracking-[1.5%] text-black">
              5 Oktober 2025
            </span>
          </div>

          <div className="flex flex-col gap-[10px]">
            <div className="font-inter font-semibold text-[14px] leading-[20px]">
              Keseringan Perbaruan Otomatis
            </div>

            <div className="flex items-start gap-3">
              <Select
                value={interval}
                onValueChange={(v) => handleIntervalChange(v || undefined)}
              >
                <SelectTrigger
                  aria-label="Pilih Interval Waktu"
                  className="w-[350px] h-[36px]"
                >
                  <SelectValue placeholder="Pilih Interval Waktu" />
                </SelectTrigger>
                <SelectContent>
                  {INTERVALS.map((it) => (
                    <SelectItem key={it.value} value={it.value}>
                      {it.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <div className="flex items-center gap-3">
                <Button
                  disabled={!interval || saved}
                  onClick={handleSave}
                  className="h-[36px]"
                >
                  Simpan Pilihan
                </Button>

                {/* green checkmark 8px away when saved */}
                {saved && (
                  <Check className="text-green-600" style={{ marginLeft: 8 }} />
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Third div: Perbarui Manual + Kategori */}
        <div className="flex flex-col gap-[10px] w-full">
          <div className="font-inter font-medium text-[20px] leading-[150%] tracking-[1.5%] text-neutral-900">
            Perbarui Manual
          </div>

          <div className="flex flex-col gap-2">
            <div className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-neutral-900">
              Kategori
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
                        // Radix can pass boolean or "indeterminate"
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
                    {/* hidden checkmark 12px beside text when accessed */}
                    {accessed && (
                      <Check className="text-green-600 size-4" style={{ marginLeft: 6 }} />
                    )}
                  </label>
                )
              })}
            </div>
          </div>
        </div>

        {/* Fourth div: Run Button */}
        <div>
          <Button
            onClick={handleRun}
            disabled={!anyCategorySelected}
            className="bg-black text-white w-[125px] h-[39px] flex items-center justify-start gap-3 pl-3"
          >
            <Terminal className="size-6 text-white" />
            <span className="font-geist font-medium text-[14px] leading-[150%] tracking-[0.5%] text-white">
              Jalankan
            </span>
          </Button>
        </div>
      </div>
    </div>
  )
}
