import { useState } from "react"
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { ArrowDown, ArrowUp, ArrowUpDown, Pencil, Globe, ClipboardList, CalendarPlus } from "lucide-react"

type SortState = "asc" | "desc" | "none"

export default function KelolaInformasi() {
  const [sortConfig, setSortConfig] = useState<{ key: string; direction: SortState }>({ key: "", direction: "none" })

  // Dummy data
  const [data] = useState(
    Array.from({ length: 24 }, (_, i) => ({
      id: i + 1,
      col1: `Row ${i + 1} - Col 1`,
      col2: `Row ${i + 1} - Col 2`,
      col3: (i + 1) % 4 === 0 ? `https://example.com/source-${i + 1}` : `Row ${i + 1} - Col 3`,
      col4: `Row ${i + 1} - Col 4`,
    }))
  )

  const cycleSort = (key: string) => {
    if (sortConfig.key !== key) {
      setSortConfig({ key, direction: "asc" })
    } else {
      if (sortConfig.direction === "asc") {
        setSortConfig({ key, direction: "desc" })
      } else if (sortConfig.direction === "desc") {
        setSortConfig({ key, direction: "none" })
      } else {
        setSortConfig({ key, direction: "asc" })
      }
    }
  }

  const renderSortIcon = (key: string) => {
    const direction = sortConfig.key === key ? sortConfig.direction : "none"
    if (direction === "asc") return <ArrowUp className="h-4 w-4" />
    if (direction === "desc") return <ArrowDown className="h-4 w-4" />
    return <ArrowUpDown className="h-4 w-4 opacity-50" />
  }

  // Check if string is a valid URL
  const isValidUrl = (string: string) => {
    try {
      new URL(string)
      return true
    } catch {
      return false
    }
  }

  // Format date to dd/mm/yyyy
  const formatDate = (dateString: string) => {
    // If it looks like a date string (YYYY-MM-DD), convert it
    if (dateString.match(/^\d{4}-\d{2}-\d{2}$/)) {
      const [year, month, day] = dateString.split("-")
      return `${day}/${month}/${year}`
    }
    // Otherwise, create a fake date from the string for demo purposes
    const date = new Date()
    const day = String(date.getDate()).padStart(2, "0")
    const month = String(date.getMonth() + 1).padStart(2, "0")
    const year = date.getFullYear()
    return `${day}/${month}/${year}`
  }

  return (
    <Table className="w-full">
      <TableCaption>
        {data.length === 0 ? (
          <div>
            Belum ada informasi. <a href="/TambahkanInformasi" className="text-blue-500 underline hover:text-blue-800">Tambahkan informasi baru</a>
          </div>
        ) : (
          "Daftar informasi publik"
        )}
      </TableCaption>
      <TableHeader>
        <TableRow>
          {/* No column */}
          <TableHead className="w-12 px-2 py-2.5 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
            No
          </TableHead>

          {/* Nama Informasi */}
          <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
            <div className="flex items-center gap-2">
              <span>Nama Informasi</span>
              <button onClick={() => cycleSort("col1")}>{renderSortIcon("col1")}</button>
            </div>
          </TableHead>

          {/* Kategori Informasi */}
          <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
            <div className="flex items-center gap-2">
              <span>Kategori Informasi</span>
              <button onClick={() => cycleSort("col2")}>{renderSortIcon("col2")}</button>
            </div>
          </TableHead>

          {/* Sumber */}
          <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
            <div className="flex items-center justify-end gap-2">
              <span>Sumber</span>
              <button onClick={() => cycleSort("col3")}>{renderSortIcon("col3")}</button>
            </div>
          </TableHead>

          {/* Tanggal */}
          <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
            <div className="flex items-center justify-end gap-2">
              <span>Tanggal</span>
              <button onClick={() => cycleSort("col4")}>{renderSortIcon("col4")}</button>
            </div>
          </TableHead>

          {/* Edit column */}
          <TableHead className="w-32 px-2 py-2"></TableHead>

          {/* Empty column */}
          <TableHead className="w-32 px-2 py-2"></TableHead>
        </TableRow>
      </TableHeader>

      <TableBody>
        {data.map((row, index) => (
          <TableRow key={row.id}>
            <TableCell className="text-center font-medium">{index + 1}</TableCell>
            <TableCell className="text-start">{row.col1}</TableCell>
            <TableCell className="text-start">{row.col2}</TableCell>
            <TableCell className="text-start">
              <div className="flex items-center justify-start gap-2">
                {isValidUrl(row.col3) ? (
                  <>
                    <Globe className="h-6 w-6" />
                    <a
                      href={row.col3}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="underline hover:text-blue-600"
                    >
                      {row.col3}
                    </a>
                  </>
                ) : (
                  <>
                    <ClipboardList className="h-6 w-6" />
                    <span>input manual</span>
                  </>
                )}
              </div>
            </TableCell>
            <TableCell className="text-end">
              <div className="flex items-center justify-end gap-2">
                <CalendarPlus className="h-6 w-6" />
                <span>{formatDate(row.col4)}</span>
              </div>
            </TableCell>
            <TableCell className="text-right">
              <a
                href="/DetailInformasi"
                // Replace with actual detail page link, e.g., `/DetailInformasi/${row.id}`
                className="inline-flex items-center gap-1 font-bold hover:underline"
              >
                <Pencil className="h-4 w-4" />
                Edit
              </a>
            </TableCell>
            <TableCell></TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}