import { Outlet, useLocation } from "react-router-dom"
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

// Breadcrumb configuration mapping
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
  // Check exact match in config
  if (breadcrumbConfig[pathname]) {
    return breadcrumbConfig[pathname]
  }

  // Check for detail routes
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

  // Search in sidebar data for matching routes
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
      <div className="min-h-screen flex w-screen">
        <AppSidebar />

        {/* force main to stretch */}
        <main className="flex-1 w-full p-6 flex flex-col">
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
                        <BreadcrumbLink href={breadcrumb.parentUrl} className="hover:text-foreground cursor-pointer">
                          {breadcrumb.parent}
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

          {/* Outlet must also be full width */}
          <div className="flex-1 w-full overflow-x-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </SidebarProvider>
  )
}
