// TODO: Implement DetailPermohonan page
// 1. Display and Content Structure (Major - Core functionality)
//    - [ ] Create read-only display mimicking FormPermohonan layout (reference FormPermohonan.tsx structure)
//    - [ ] Replace all form inputs with pre-filled, uneditable elements (spans, paragraphs, disabled inputs)
//    - [ ] Populate fields from database data: nama, nik, alamat, pekerjaan, telepon, email, rincianInformasi, tujuanPenggunaan, caraPeroleh, caraSalinan
//    - [ ] Handle file upload sections: display images/pictures below "choose file" texts (e.g., KTP, ToR previews)
//    - [ ] Ensure all fields are non-interactive (no editing, no submission)
//    - [ ] Add status display with icons/colors (green check for Disetujui, red X for Ditolak)
// 2. Layout Hierarchy and Structure (Major - Layout integration)
//    - [ ] Implement nested layout: LayoutSidebar > LayoutForm > DetailPermohonan
//    - [ ] Modify LayoutForm for DetailPermohonan-specific arrangement (reference LayoutForm.tsx grid structure)
//    - [ ] Create 2 mini arrangements in DetailPermohonan based on caller:
//       - From AntrianPermohonan: emphasize "menunggu" status, show pending actions/hints
//       - From RiwayatPermohonan: emphasize final status (Disetujui/Ditolak), show approval notes
//    - [ ] Use conditional rendering for mini layouts (props or URL params)
// 3. Routing and Navigation (Medium - URL handling)
//    - [ ] Enable navigation from both AntrianPermohonan and RiwayatPermohonan pages
//    - [ ] Implement URL structure: /DetailPermohonan?id=1&source=antrian or /DetailPermohonan?id=1&source=riwayat
//    - [ ] Parse URL params to determine caller and mini layout
//    - [ ] Fetch data from shared database (/api/permintaan) using ID, filter by status if needed
// 4. Template and Implementation Notes (Minor - Polish and extras)
//    - [ ] Add loading states during data fetching
//    - [ ] Handle error states (e.g., "Data not found" for invalid ID)
//    - [ ] Ensure responsiveness and accessibility (ARIA labels for read-only elements)
//    - [ ] Add navigation back to list pages (buttons/links)
//    - [ ] Define TypeScript types for data structures (reference FormPermohonan schema)
export default function DetailPermohonan() {
  return (
    <div>
      <h1>Detail Permohonan</h1>
      {/* TODO: Implement the page content */}
    </div>
  );
}
