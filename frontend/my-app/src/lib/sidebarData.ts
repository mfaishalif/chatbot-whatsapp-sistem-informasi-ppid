/**
 * File: frontend/my-app/src/lib/sidebarData.ts
 * Deskripsi: Data navigasi untuk sidebar aplikasi.
 */

// Data navigasi sidebar
export function getSidebarData(pathname: string) {
  return {
    navMain: [
      {
        title: "Kelola Permohonan Informasi",
        url: "#",
        icon: "Clipboard",
        items: [
          { title: "Antrian Permohonan", url: "/permohonan/antrian", isActive: pathname === "/permohonan/antrian" },
          { title: "Riwayat Permohonan", url: "/permohonan/riwayat", isActive: pathname === "/permohonan/riwayat" },
        ],
      },
      {
        title: "Kelola KnowledgeBase",
        url: "#",
        icon: "Globe",
        items: [
          { title: "Daftar Informasi", url: "/informasi/daftar", isActive: pathname === "/informasi/daftar" },
          { title: "Tambahkan Informasi", url: "/informasi/tambah", isActive: pathname === "/informasi/tambah" },
        ],
      },
    ],
  }
}