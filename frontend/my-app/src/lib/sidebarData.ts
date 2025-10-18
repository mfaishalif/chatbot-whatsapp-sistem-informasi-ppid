// Sidebar navigation data
export function getSidebarData(pathname: string) {
  return {
    navMain: [
      {
        title: "Kelola Permohonan Informasi",
        url: "#",
        icon: "Clipboard",
        items: [
          { title: "Antrian Permohonan", url: "/AntrianPermohonan", isActive: pathname === "/AntrianPermohonan" },
          { title: "History Permohonan", url: "#", isActive: pathname === "#" },
        ],
      },
      {
        title: "Kelola Informasi Publik",
        url: "#",
        icon: "Globe",
        items: [
          { title: "Kelola Informasi", url: "/KelolaInformasi", isActive: pathname === "/KelolaInformasi" },
          { title: "Tambahkan Informasi", url: "#", isActive: pathname === "#" },
        ],
      },
    ],
  }
}