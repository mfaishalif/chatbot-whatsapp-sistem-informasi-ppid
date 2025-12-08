/**
 * File: frontend/my-app/src/layouts/LayoutSidebar.tsx
 * Deskripsi: Layout utama dengan sidebar navigasi dan breadcrumb.
 */
import { Outlet, useLocation, Link } from "react-router-dom"
import { SidebarProvider, SidebarTrigger } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/app-sidebar"
import { Separator } from "@/components/ui/separator"
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from "@/components/ui/breadcrumb"
import { getSidebarData } from "@/lib/sidebarData"

interface BreadcrumbPath {
  parent?: string
  current: string
  parentUrl?: string
  isStandalone: boolean
}

// Konfigurasi pemetaan breadcrumb
const breadcrumbConfig: Record<string, BreadcrumbPath> = {
  "/": { parent: undefined, current: "Beranda", isStandalone: true },
  "/beranda": { parent: undefined, current: "Beranda", isStandalone: true },
  "/kelola-scraping": { parent: undefined, current: "Kelola Scraping", isStandalone: true },
  "/permohonan/buat": {
    parent: "Kelola Permohonan Informasi",
    current: "Buat Permohonan Informasi",
    parentUrl: "/permohonan/antrian",
    isStandalone: false,
  },
}

function getBreadcrumb(pathname: string): BreadcrumbPath {
  // Normalisasi pathname: hapus slash di akhir jika bukan root, dan ubah ke huruf kecil
  const normalizedPath = (pathname.length > 1 && pathname.endsWith('/')
    ? pathname.slice(0, -1)
    : pathname).toLowerCase();

  // Cek kecocokan tepat di konfigurasi
  if (breadcrumbConfig[normalizedPath]) {
    return breadcrumbConfig[normalizedPath]
  }

  // Cek untuk rute detail
  if (pathname.startsWith("/permohonan/detail/")) {
    return {
      parent: "Kelola Permohonan Informasi",
      current: "Detail Permohonan",
      parentUrl: "/permohonan/riwayat",
      isStandalone: false,
    }
  }

  if (pathname.startsWith("/informasi/detail/")) {
    return {
      parent: "Kelola KnowledgeBase",
      current: "Detail Informasi",
      parentUrl: "/informasi/daftar",
      isStandalone: false,
    }
  }

  // Cari di data sidebar untuk rute yang cocok
  const sidebarData = getSidebarData(pathname)
  for (const group of sidebarData.navMain) {
    for (const item of group.items) {
      if (item.url === pathname) {
        return {
          parent: group.title,
          current: item.title,
          parentUrl: undefined,
          isStandalone: false,
        }
      }
    }
  }

  // Fallback - standalone
  return { parent: undefined, current: "Halaman", isStandalone: true }
}

export default function Sidebar() {
  const location = useLocation()
  const { pathname } = location
  const breadcrumb = getBreadcrumb(pathname)

  return (
    <SidebarProvider>
      <div className="min-h-screen flex w-full">
        <AppSidebar />

        {/* paksa main untuk merenggang */}
        <main className="flex-1 w-full p-4 flex flex-col min-w-0">
          <div className="self-start mb-4 flex items-center gap-2">
            <SidebarTrigger className="-ml-1" />
            <Separator orientation="vertical" className="h-4" />
            <Breadcrumb>
              <BreadcrumbList>
                {breadcrumb.isStandalone ? (
                  // Standalone route - tampil hanya current page
                  <BreadcrumbItem>
                    <BreadcrumbPage>{breadcrumb.current}</BreadcrumbPage>
                  </BreadcrumbItem>
                ) : (
                  // Routes dengan parent - tampil format parent > child
                  <>
                    <BreadcrumbItem className="hidden md:block">
                      {breadcrumb.parentUrl ? (
                        <BreadcrumbLink asChild className="hover:text-foreground cursor-pointer">
                          <Link to={breadcrumb.parentUrl}>
                            {breadcrumb.parent}
                          </Link>
                        </BreadcrumbLink>
                      ) : (
                        <span className="text-muted-foreground">{breadcrumb.parent}</span>
                      )}
                    </BreadcrumbItem>
                    <BreadcrumbSeparator className="hidden md:block" />
                    <BreadcrumbItem>
                      <BreadcrumbPage>{breadcrumb.current}</BreadcrumbPage>
                    </BreadcrumbItem>
                  </>
                )}
              </BreadcrumbList>
            </Breadcrumb>
          </div>

          {/* Outlet juga harus full width */}
          <div className="flex-1 w-full overflow-x-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </SidebarProvider>
  )
}
