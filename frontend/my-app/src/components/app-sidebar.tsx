import { ChevronRight, Home, Clipboard, Code2, Globe } from "lucide-react"
import { useLocation } from "react-router-dom"
import { getSidebarData } from "@/lib/sidebarData"
import React from "react"
import { useNavigate } from "react-router-dom"
import LogoBojonegoro from "@/assets/Logo-Bojonegoro.png"

import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar"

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
  const location = useLocation()
  const { pathname } = location
  const navigate = useNavigate()
  const data = getSidebarData(pathname)
  return (
    <Sidebar className="flex px-4 flex-col items-start shrink-0 border-r bg-neutral-50">
      {/* User Mini Profile Components */}
      <div className="w-59.5 h-20 min-h-9 px-3 py-2 bg-neutral-50 rounded-md inline-flex justify-start items-center gap-3">
        <div data-size="Large" data-type="Avatar" className="w-10 h-10 relative">
          <div data-picture="On" data-roundness-type="Round" data-size="Regular" className="w-8 h-8 left-[4px] top-[4px] absolute overflow-hidden">
          <img className="w-8 h-8 left-0 top-0 absolute rounded-full" src={LogoBojonegoro} />
          </div>
        </div>
        <div className="flex-1 inline-flex flex-col items-start justify-center">
          <div className="text-neutral-900 text-sm font-normal leading-tight tracking-tight">
            PPID
          </div>
          <div className="text-neutral-900 text-xs font-normal leading-none tracking-tight">
            Bojonegoro
          </div>
        </div>
      </div>

      {/* Sidebar Contents */}
      <SidebarContent className= "max-h-fit overflow-y-auto">
        <SidebarGroup>
          <SidebarGroupLabel className="self-stretch px-2 py-1.5 rounded-sm inline-flex justify-start items-center gap-2 text-black text-lg font-semibold font-sans">
            Dashboard
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {/* Beranda (non-collapsible) */}
              <SidebarMenuItem>
                <SidebarMenuButton asChild>
                  <a href="/Beranda" className={pathname === "/Beranda" ? "bg-neutral-200 font-normal flex items-start gap-2" : "flex items-start gap-2"}>
                    <Home />
                    <span>Beranda</span>
                  </a>
                </SidebarMenuButton>
              </SidebarMenuItem>

              {/* Collapsible menus */}
              {data.navMain.map((group) => (
                <Collapsible
                  key={group.title}
                  defaultOpen
                  className="group/collapsible"
                >
                  <SidebarMenuItem>
                    {/* Collapsible trigger styled like a menu item */}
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

                    {/* Submenu items, also styled the same */}
                    <CollapsibleContent>
                      <SidebarMenu className="pl-6 text-neutral-700">
                        {group.items.map((subItem) => (
                          <SidebarMenuItem key={subItem.title}>
                            <SidebarMenuButton
                              asChild
                              className={subItem.isActive ? "bg-neutral-200 font-normal" : "font-normal"}
                            >
                              <a href={subItem.url}>{subItem.title}</a>
                            </SidebarMenuButton>
                          </SidebarMenuItem>
                        ))}
                      </SidebarMenu>
                    </CollapsibleContent>
                  </SidebarMenuItem>
                </Collapsible>
              ))}

              {/* Kelola Scraping (non-collapsible) */}
              <SidebarMenuItem>
                <SidebarMenuButton asChild className={pathname === "/KelolaScraping" ? "bg-neutral-200 font-normal" : "font-normal"}>
                  <a href="/KelolaScraping">
                    <Code2 />
                    <span>Kelola Scraping</span>
                  </a>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      
      {/* New styled logout button with adjusted spacing */}
      <button
        onClick={() => navigate("/login")}
        className="w-full h-8 py-1 bg-neutral-900 text-white rounded-lg hover:bg-neutral-800 transition-colors text-sm"
      >
        Log out
      </button>
    </Sidebar>
  )
}

export { Sidebar }
