/**
 * File: frontend/my-app/src/components/app-sidebar.tsx
 * Deskripsi: Komponen sidebar utama aplikasi.
 */
import { ChevronRight, Home, Clipboard, Code2, Globe, MoreVertical, LogOut } from "lucide-react"
import { useAuth } from "@/contexts/AuthContext"
import { useLocation, Link, useNavigate } from "react-router-dom"
import { getSidebarData } from "@/lib/sidebarData"
import React, { useState, useEffect } from "react"
import LogoBojonegoro from "@/assets/Logo-Bojonegoro.png"

import {
  Sidebar,
  SidebarContent,
  SidebarHeader,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"

const icons: Record<string, React.ElementType> = {
  Globe,
  Clipboard,
}

export function AppSidebar() {
  const { logout } = useAuth()
  const location = useLocation()
  const { pathname } = location
  const navigate = useNavigate()
  const data = getSidebarData(pathname)

  // State untuk melacak status buka/tutup grup yang dapat dilipat
  const [openGroups, setOpenGroups] = useState<Record<string, boolean>>(() => {
    // Inisialisasi dari localStorage atau default ke false
    const saved = localStorage.getItem("sidebarOpenGroups")
    return saved ? JSON.parse(saved) : {}
  })

  // Perbarui openGroups ketika grup menjadi aktif (ekspansi otomatis)
  useEffect(() => {
    const newOpenGroups = { ...openGroups }
    let changed = false

    data.navMain.forEach((group) => {
      const isGroupActive = group.items.some((item) => item.isActive)
      if (isGroupActive && !newOpenGroups[group.title]) {
        newOpenGroups[group.title] = true
        changed = true
      }
    })

    if (changed) {
      setOpenGroups(newOpenGroups)
      localStorage.setItem("sidebarOpenGroups", JSON.stringify(newOpenGroups))
    }
  }, [pathname, data.navMain]) // Bergantung pada pathname untuk memeriksa ulang status aktif

  const handleOpenChange = (title: string, isOpen: boolean) => {
    const newOpenGroups = { ...openGroups, [title]: isOpen }
    setOpenGroups(newOpenGroups)
    localStorage.setItem("sidebarOpenGroups", JSON.stringify(newOpenGroups))
  }

  return (
    <Sidebar className="flex px-4 flex-col items-start shrink-0 border-r bg-neutral-50">
      {/* Header Sidebar dengan Profil Pengguna dan Menu Kebab */}
      <SidebarHeader>
        <SidebarMenu>
          <SidebarMenuItem>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <SidebarMenuButton
                  size="lg"
                  className="data-[state=open]:bg-sidebar-accent data-[state=open]:text-sidebar-accent-foreground"
                >
                  <div className="py-5 flex aspect-square size-8 items-center justify-center rounded-lg">
                    <img src={LogoBojonegoro} className="size-8 rounded-full" alt="Logo" />
                  </div>
                  <div className="grid flex-1 text-left text-sm leading-tight">
                    <span className="truncate font-semibold">PPID</span>
                    <span className="truncate text-xs">Bojonegoro</span>
                  </div>
                  <MoreVertical className="ml-auto size-4" />
                </SidebarMenuButton>
              </DropdownMenuTrigger>
              <DropdownMenuContent
                className="w-[--radix-dropdown-menu-trigger-width] min-w-56 rounded-lg"
                side="bottom"
                align="end"
                sideOffset={4}
              >
                <DropdownMenuItem onClick={() => {
                  logout()
                  navigate("/login")
                }}>
                  <LogOut className="mr-2 size-4" />
                  Log out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>

      {/* Konten Sidebar */}
      <SidebarContent className="max-h-fit overflow-y-auto">
        <SidebarGroup>
          <SidebarGroupLabel className="self-stretch px-2 py-1.5 rounded-sm inline-flex justify-start items-center gap-2 text-black text-lg font-semibold font-sans">
            Dashboard
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {/* Beranda (tidak dapat dilipat) */}
              <SidebarMenuItem>
                <SidebarMenuButton asChild>
                  <Link to="/beranda" className={pathname === "/beranda" ? "bg-neutral-200 font-normal flex items-start gap-2" : "flex items-start gap-2"}>
                    <Home />
                    <span>Beranda</span>
                  </Link>
                </SidebarMenuButton>
              </SidebarMenuItem>

              {/* Menu yang dapat dilipat */}
              {data.navMain.map((group) => {
                return (
                  <Collapsible
                    key={group.title}
                    open={openGroups[group.title] || false}
                    onOpenChange={(isOpen) => handleOpenChange(group.title, isOpen)}
                    className="group/collapsible"
                  >
                    <SidebarMenuItem>
                      {/* Pemicu collapsible ditata seperti item menu */}
                      <CollapsibleTrigger asChild>
                        <SidebarMenuButton
                          className="flex items-start gap-2 text-left whitespace-normal w-full h-auto"
                        >
                          {icons[group.icon] && React.createElement(icons[group.icon], { className: "w-4 h-4 flex-shrink-0 self-center" })}
                          <span className="flex-1 whitespace-normal break-words leading-snug">
                            {group.title}
                          </span>
                          <ChevronRight className="ml-auto transition-transform group-data-[state=open]/collapsible:rotate-90 self-center" />
                        </SidebarMenuButton>
                      </CollapsibleTrigger>

                      {/* Item submenu, juga ditata sama */}
                      <CollapsibleContent>
                        <SidebarMenu className="pl-6 text-neutral-700">
                          {group.items.map((subItem) => (
                            <SidebarMenuItem key={subItem.title}>
                              <SidebarMenuButton
                                asChild
                                className={subItem.isActive ? "bg-neutral-200 font-normal" : "font-normal"}
                              >
                                <Link to={subItem.url}>{subItem.title}</Link>
                              </SidebarMenuButton>
                            </SidebarMenuItem>
                          ))}
                        </SidebarMenu>
                      </CollapsibleContent>
                    </SidebarMenuItem>
                  </Collapsible>
                )
              })}

              {/* Kelola Scraping (non-collapsible) */}
              <SidebarMenuItem>
                <SidebarMenuButton asChild className={pathname === "/kelola-scraping" ? "bg-neutral-200 font-normal" : "font-normal"}>
                  <Link to="/kelola-scraping">
                    <Code2 />
                    <span>Kelola Scraping</span>
                  </Link>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
    </Sidebar>
  )
}

export { Sidebar }
