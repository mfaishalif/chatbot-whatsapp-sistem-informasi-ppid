import { useState, useEffect, useMemo } from "react"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { ArrowDown, ArrowUp, ArrowUpDown, Pencil, Globe, ClipboardList, CalendarPlus } from "lucide-react"
import EmptyState from "@/components/ui/EmptyState"

type SortState = "asc" | "desc" | "none"

type Informasi = {
  id: number
  title: string
  category: string | null
  source_url: string
  scraped_at: string
  is_manual_input: boolean
}

export default function KelolaInformasi() {
  const [sortConfig, setSortConfig] = useState<{ key: string; direction: SortState }>({ key: "", direction: "none" })
  const [data, setData] = useState<Informasi[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch("http://localhost:8000/api/informasi")
        if (!response.ok) {
          throw new Error("Failed to fetch data")
        }
        const result = await response.json()
        setData(result)
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message)
        } else {
          setError("An unknown error occurred")
        }
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [])

  const sortedData = useMemo(() => {
    const sortableItems = [...data]
    if (sortConfig.direction !== "none") {
      sortableItems.sort((a, b) => {
        const aValue = a[sortConfig.key as keyof Informasi]
        const bValue = b[sortConfig.key as keyof Informasi]

        if (aValue == null && bValue == null) return 0
        if (aValue == null) return sortConfig.direction === "asc" ? 1 : -1
        if (bValue == null) return sortConfig.direction === "asc" ? -1 : 1

        if (aValue < bValue) {
          return sortConfig.direction === "asc" ? -1 : 1
        }
        if (aValue > bValue) {
          return sortConfig.direction === "asc" ? 1 : -1
        }
        return 0
      })
    }
    return sortableItems
  }, [data, sortConfig])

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

  // Format date to dd/mm/yyyy
  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    if (isNaN(date.getTime())) {
      return dateString
    }
    const day = String(date.getDate()).padStart(2, "0")
    const month = String(date.getMonth() + 1).padStart(2, "0")
    const year = date.getFullYear()
    return `${day}/${month}/${year}`
  }

  if (loading) {
    return <div>Loading...</div>
  }

  if (error) {
    return <div>Error: {error}</div>
  }

  return (
    <>
      {data.length === 0 ? (
        <EmptyState
          message="Belum ada informasi"
          description={
            <span>
              Belum ada informasi. <a href="/TambahkanInformasi" className="text-blue-500 underline hover:text-blue-800">Tambahkan informasi baru</a>
            </span>
          }
        />
      ) : (
        <Table className="w-full">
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
                  <button onClick={() => cycleSort("title")}>{renderSortIcon("title")}</button>
                </div>
              </TableHead>

              {/* Kategori Informasi */}
              <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
                <div className="flex items-center gap-2">
                  <span>Kategori Informasi</span>
                  <button onClick={() => cycleSort("category")}>{renderSortIcon("category")}</button>
                </div>
              </TableHead>

              {/* Sumber */}
              <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
                <div className="flex items-center justify-start gap-2">
                  <span>Sumber</span>
                  <button onClick={() => cycleSort("source_url")}>{renderSortIcon("source_url")}</button>
                </div>
              </TableHead>

              {/* Tanggal */}
              <TableHead className="w-48 px-2 py-2 text-neutral-900 text-sm font-bold leading-tight tracking-tight font-sans">
                <div className="flex items-center justify-end gap-2">
                  <span>Tanggal</span>
                  <button onClick={() => cycleSort("scraped_at")}>{renderSortIcon("scraped_at")}</button>
                </div>
              </TableHead>

              {/* Edit column */}
              <TableHead className="w-32 px-2 py-2"></TableHead>

              {/* Empty column */}
              <TableHead className="w-32 px-2 py-2"></TableHead>
            </TableRow>
          </TableHeader>

          <TableBody>
            {sortedData.map((row, index) => (
              <TableRow key={row.id}>
                <TableCell className="text-center font-medium">{index + 1}</TableCell>
                <TableCell className="text-start">{row.title}</TableCell>
                <TableCell className="text-start">{row.category || "-"}</TableCell>
                <TableCell className="text-start">
                  <div className="flex items-center justify-start gap-2">
                    {!row.is_manual_input ? (
                      <>
                        <Globe className="h-6 w-6" />
                        <a
                          href={row.source_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="underline hover:text-blue-600"
                        >
                          {row.source_url}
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
                    <span>{formatDate(row.scraped_at)}</span>
                  </div>
                </TableCell>
                <TableCell className="text-right">
                  <a
                    href={`/DetailInformasi?id=${row.id}`}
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
      )}
    </>
  )
}