import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Card } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';

export default function Beranda() {
  // Template data untuk chart
  const chartData = [
    { month: 'Apr 2024', diterima: 12, ditolak: 3 },
    { month: 'Mei 2024', diterima: 14, ditolak: 2 },
    { month: 'Jun 2024', diterima: 10, ditolak: 4 },
    { month: 'Jul 2024', diterima: 16, ditolak: 3 },
    { month: 'Agu 2024', diterima: 18, ditolak: 2 },
    { month: 'Sep 2024', diterima: 15, ditolak: 5 },
  ];

  // Template data untuk tabel permohonan terbaru
  const permohonanTerbaru = [
    { no: '001', tiket: '#2024-0001', nama: 'Budi Santoso', status: 'Disetujui', waktu: '2 hari lalu' },
    { no: '002', tiket: '#2024-0002', nama: 'Siti Nurhaliza', status: 'Pending', waktu: '1 hari lalu' },
    { no: '003', tiket: '#2024-0003', nama: 'Ahmad Wijaya', status: 'Ditolak', waktu: '3 hari lalu' },
    { no: '004', tiket: '#2024-0004', nama: 'Rina Kusuma', status: 'Disetujui', waktu: '5 hari lalu' },
    { no: '005', tiket: '#2024-0005', nama: 'Hendra Gunawan', status: 'Pending', waktu: '1 minggu lalu' },
  ];

  // Template data untuk knowledge base terbaru
  const knowledgeBaseTerbaru = [
    { no: '1', nama: 'Laporan Keuangan 2024', kategori: 'Laporan Keuangan', tanggal: '12/11/2024' },
    { no: '2', nama: 'Peraturan Daerah Baru', kategori: 'Peraturan', tanggal: '10/11/2024' },
    { no: '3', nama: 'Data Penduduk Triwulan Q3', kategori: 'Data Statistik', tanggal: '08/11/2024' },
    { no: '4', nama: 'Anggaran Pembangunan', kategori: 'Anggaran', tanggal: '05/11/2024' },
    { no: '5', nama: 'Kebijakan Lingkungan', kategori: 'Kebijakan', tanggal: '02/11/2024' },
  ];

  return (
    <div className="w-full flex flex-col gap-7 p-8">
      {/* Header */}
      <div className="flex flex-col gap-4">
        <h1 className="text-4xl font-bold text-neutral-900">
          Selamat Datang di Dashboard PPID Kabupaten Bojonegoro
        </h1>
        <p className="text-lg text-neutral-600">
          Portal Informasi Publik untuk transparansi dan akses informasi Pemerintah Kabupaten Bojonegoro
        </p>
      </div>

      {/* Stat Cards Row */}
      <div className="flex gap-7 w-full max-w-6xl mx-auto">
        {/* Card 1 - Permohonan Baru */}
        <Card className="flex-1 h-48 flex flex-col gap-6 justify-center items-center">
          <p className="font-bold text-base leading-[150%] text-neutral-900 text-center">PERMOHONAN BARU</p>
          <div className="flex flex-col items-center">
            <p className="font-inter font-extrabold text-[48px] leading-[150%] tracking-[-1.2%] text-neutral-900">12</p>
            <span className="font-inter font-medium italic text-sm leading-[150%] tracking-[0.5%] text-gray-400">Permohonan</span>
          </div>
        </Card>

        {/* Card 2 - Dekat Batas Waktu */}
        <Card className="flex-1 h-48 flex flex-col gap-6 justify-center items-center">
          <p className="font-bold text-base leading-[150%] text-neutral-900 text-center">DEKAT BATAS WAKTU</p>
          <div className="flex flex-col items-center">
            <p className="font-inter font-extrabold text-[48px] leading-[150%] tracking-[-1.2%] text-neutral-900">3</p>
            <span className="font-inter font-medium italic text-sm leading-[150%] tracking-[0.5%] text-gray-400">Permohonan</span>
          </div>
        </Card>

        {/* Card 3 - Status Bulan Ini */}
        <Card className="flex-1 h-48 flex flex-col gap-6 justify-center items-center">
          <p className="font-bold text-base leading-[150%] text-neutral-900 text-center">STATUS BULAN INI</p>
          <div className="flex flex-col items-center w-full">
            <div className="flex gap-3 justify-center w-full">
              <div className="flex flex-col items-center flex-1">
                <p className="font-inter font-extrabold text-[48px] leading-[150%] tracking-[-1.2%] text-neutral-900">12</p>
                <span className="font-inter font-medium italic text-sm leading-[150%] tracking-[0.5%] text-gray-400">Disetujui</span>
              </div>
              <Separator orientation="vertical" className="h-auto bg-gray-600" />
              <div className="flex flex-col items-center flex-1">
                <p className="font-inter font-extrabold text-[48px] leading-[150%] tracking-[-1.2%] text-neutral-900">3</p>
                <span className="font-inter font-medium italic text-sm leading-[150%] tracking-[0.5%] text-gray-400">Ditolak</span>
              </div>
            </div>
          </div>
        </Card>

        {/* Card 4 - Knowledge Base */}
        <Card className="flex-1 h-48 flex flex-col gap-6 justify-center items-center">
          <p className="font-bold text-base leading-[150%] text-neutral-900 text-center">KNOWLEDGE BASE</p>
          <div className="flex flex-col items-center">
            <p className="font-inter font-extrabold text-[48px] leading-[150%] tracking-[-1.2%] text-neutral-900">12</p>
            <span className="font-inter font-medium italic text-sm leading-[150%] tracking-[0.5%] text-gray-400">Informasi</span>
          </div>
        </Card>
      </div>

      {/* Chart Section */}
      <div className="flex flex-col gap-7">
        <h2 className="font-inter font-semibold text-[30px] leading-9 tracking-[-0.75%] text-neutral-900">Grafik Tren Permohonan</h2>
        <div className="bg-white border border-neutral-200 p-6">
          {/* TODO: Backend - Fetch chart data from API endpoint */}
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="diterima" stroke="#22c55e" strokeWidth={2} name="Diterima" />
              <Line type="monotone" dataKey="ditolak" stroke="#f97316" strokeWidth={2} name="Ditolak" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Latest Requests Table */}
      <div className="flex flex-col gap-7">
        <h2 className="font-inter font-semibold text-[30px] leading-9 tracking-[-0.75%] text-neutral-900">Aksi Cepat - Permohonan Terbaru</h2>
        <div className="bg-white border border-neutral-200 overflow-hidden">
          {/* TODO: Backend - Fetch latest requests from API endpoint */}
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-12 text-neutral-900 font-semibold border border-neutral-200">No</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">No. Tiket</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Nama Pemohon</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Status</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Waktu</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Aksi</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {permohonanTerbaru.map((item, idx) => (
                <TableRow key={idx} className={idx % 2 === 0 ? 'bg-neutral-50' : 'bg-white'}>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.no}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.tiket}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.nama}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.status}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.waktu}</TableCell>
                  <TableCell
                    className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200 underline cursor-pointer hover:text-blue-600"
                    onClick={() => window.location.href = `/permohonan/detail/${item.no}`}
                  >
                    Lihat Detail
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </div>

      {/* Latest Knowledge Base Table */}
      <div className="flex flex-col gap-7">
        <h2 className="font-inter font-semibold text-[30px] leading-9 tracking-[-0.75%] text-neutral-900">Histori Knowledge Base Terbaru</h2>
        <div className="bg-white border border-neutral-200 overflow-hidden">
          {/* TODO: Backend - Fetch latest knowledge base from API endpoint */}
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-12 text-neutral-900 font-semibold border border-neutral-200">No</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Nama Informasi</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Kategori</TableHead>
                <TableHead className="text-neutral-900 font-semibold border border-neutral-200">Tanggal</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {knowledgeBaseTerbaru.map((item, idx) => (
                <TableRow key={idx} className={idx % 2 === 0 ? 'bg-neutral-50' : 'bg-white'}>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.no}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.nama}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.kategori}</TableCell>
                  <TableCell className="font-normal text-base leading-[150%] text-neutral-900 border border-neutral-200">{item.tanggal}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </div>
    </div>
  );
}
