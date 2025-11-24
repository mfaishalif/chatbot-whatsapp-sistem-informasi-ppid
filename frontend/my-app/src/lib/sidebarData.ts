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
          { title: "Riwayat Permohonan", url: "/RiwayatPermohonan", isActive: pathname === "/RiwayatPermohonan" },
        ],
      },
      {
        title: "Kelola KnowledgeBase",
        url: "#",
        icon: "Globe",
        items: [
          { title: "Daftar Informasi", url: "/DaftarInformasi", isActive: pathname === "/DaftarInformasi" },
          { title: "Tambahkan Informasi", url: "/TambahkanInformasi", isActive: pathname === "/TambahkanInformasi" },
        ],
      },
    ],
  }
}