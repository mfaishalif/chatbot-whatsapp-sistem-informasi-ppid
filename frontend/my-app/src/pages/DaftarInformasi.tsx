/**
 * File: frontend/my-app/src/pages/DaftarInformasi.tsx
 * Deskripsi: Halaman untuk menampilkan daftar informasi publik yang tersedia.
 */
import { useState, useEffect } from "react"
import type { ColumnDef, PaginationState } from "@tanstack/react-table"
import { ArrowUpDown, Pencil, Globe, ClipboardList, CalendarPlus, User, Tag } from "lucide-react"
import EmptyState from "@/components/ui/EmptyState"
import ErrorState from "@/components/ui/ErrorState"
import { Link } from "react-router-dom"
import { DataTable } from "@/components/ui/data-table"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"

type Informasi = {
  id: number
  title: string
  content: string
  category: string | null
  source_url: string
  published_date: string | null
  author: string | null
  tags: string[]
  scraped_at: string
  is_manual_input: boolean
}

type PaginatedResponse = {
  items: Informasi[]
  total: number
}

export default function KelolaInformasi() {
  const [data, setData] = useState<Informasi[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // State paginasi
  const [pagination, setPagination] = useState<PaginationState>({
    pageIndex: 0,
    pageSize: 10,
  })
  const [pageCount, setPageCount] = useState(0)

  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true)
      setError(null)
      try {
        const skip = pagination.pageIndex * pagination.pageSize
        const limit = pagination.pageSize

        const response = await fetch(`/api/informasi?skip=${skip}&limit=${limit}`)
        if (!response.ok) {
          throw new Error("Gagal mengambil data")
        }
        const result: PaginatedResponse = await response.json()

        setData(result.items)
        setPageCount(Math.ceil(result.total / pagination.pageSize))
      } catch (err) {
        if (err instanceof Error) {
          setError(err.message)
        } else {
          setError("Terjadi kesalahan yang tidak diketahui")
        }
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [pagination.pageIndex, pagination.pageSize, refreshKey])

  // Format tanggal ke dd/mm/yyyy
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

  const columns: ColumnDef<Informasi>[] = [
    {
      id: "no",
      header: "No",
      cell: ({ row }) => <div className="text-left font-medium pl-2">{(pagination.pageIndex * pagination.pageSize) + row.index + 1}</div>,
      size: 60,
      minSize: 60,
      enableResizing: false,
    },
    {
      accessorKey: "title",
      header: ({ column }) => {
        return (
          <Button
            variant="ghost"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
            className="px-0 hover:bg-transparent w-full justify-start text-left"
          >
            Nama Informasi
            <ArrowUpDown className="ml-2 h-4 w-4" />
          </Button>
        )
      },
      cell: ({ row }) => (
        <div className="w-full overflow-x-auto whitespace-nowrap pb-1 custom-scrollbar">
          <div className="text-left font-medium">{row.getValue("title")}</div>
        </div>
      ),
      size: 300,
      minSize: 200,
    },
    {
      accessorKey: "category",
      header: ({ column }) => {
        return (
          <Button
            variant="ghost"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
            className="px-0 hover:bg-transparent w-full justify-start text-left"
          >
            Kategori
            <ArrowUpDown className="ml-2 h-4 w-4" />
          </Button>
        )
      },
      cell: ({ row }) => {
        const category = row.getValue("category") as string | null
        return (
          <div className="text-left">
            {category ? (
              <div className="max-w-[150px] truncate" title={category}>
                <Badge variant="secondary" className="font-normal w-full justify-start">
                  <Tag className="h-3 w-3 mr-1 flex-shrink-0" />
                  <span className="truncate">{category}</span>
                </Badge>
              </div>
            ) : (
              <span className="text-muted-foreground">-</span>
            )}
          </div>
        )
      },
      size: 200,
      minSize: 150,
    },
    {
      accessorKey: "author",
      header: "Penulis",
      cell: ({ row }) => {
        const author = row.getValue("author") as string | null
        return (
          <div className="flex items-center gap-2">
            <User className="h-4 w-4 text-muted-foreground flex-shrink-0" />
            <span className="truncate">{author || "-"}</span>
          </div>
        )
      },
      size: 180,
      minSize: 120,
    },
    {
      accessorKey: "source_url",
      header: "Sumber",
      cell: ({ row }) => {
        const isManual = row.original.is_manual_input
        const url = row.getValue("source_url") as string

        return (
          <div className="w-full overflow-x-auto whitespace-nowrap pb-1 custom-scrollbar">
            <div className="flex items-center justify-start gap-2">
              {!isManual ? (
                <>
                  <Globe className="h-4 w-4 text-blue-500 flex-shrink-0" />
                  <a
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="underline hover:text-blue-600"
                    title={url}
                  >
                    {url}
                  </a>
                </>
              ) : (
                <>
                  <ClipboardList className="h-4 w-4 text-orange-500 flex-shrink-0" />
                  <span className="text-muted-foreground">input manual</span>
                </>
              )}
            </div>
          </div>
        )
      },
      size: 250,
      minSize: 200,
    },
    {
      accessorKey: "scraped_at",
      header: ({ column }) => {
        return (
          <Button
            variant="ghost"
            onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
            className="px-0 hover:bg-transparent w-full justify-start text-left"
          >
            Tanggal
            <ArrowUpDown className="ml-2 h-4 w-4" />
          </Button>
        )
      },
      cell: ({ row }) => (
        <div className="flex items-center justify-start gap-2">
          <CalendarPlus className="h-4 w-4 text-muted-foreground" />
          <span>{formatDate(row.getValue("scraped_at"))}</span>
        </div>
      ),
      size: 150,
      minSize: 120,
    },
    {
      id: "actions",
      header: "",
      cell: ({ row }) => {
        return (
          <div className="text-left">
            <Link
              to={`/informasi/detail/${row.original.id}`}
              className="inline-flex items-center gap-1 font-bold hover:underline text-blue-600"
            >
              <Pencil className="h-4 w-4" />
              Edit
            </Link>
          </div>
        )
      },
      size: 100,
      minSize: 80,
      enableResizing: false,
    },
  ]

  if (loading && data.length === 0) {
    return <div>Memuat...</div>
  }

  if (error) {
    return (
      <ErrorState
        message={error}
        onRetry={() => setRefreshKey(prev => prev + 1)}
      />
    )
  }

  return (
    <div className="container mx-auto">
      <DataTable
        columns={columns}
        data={data}
        manualPagination={true}
        pageCount={pageCount}
        pagination={pagination}
        onPaginationChange={setPagination}
        hideSearch={true}
        emptyState={
          <EmptyState
            message="Belum ada informasi"
            description="Coba periksa kembali filter atau tambahkan data baru."
          />
        }
        hideSelectionCount={true}
      />
    </div>
  )
}