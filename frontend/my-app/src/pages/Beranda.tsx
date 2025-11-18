/**
 * File: frontend/my-app/src/pages/Beranda.tsx
 * Deskripsi: Halaman dashboard utama yang menampilkan statistik dan ringkasan aktivitas sistem.
 */
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  AreaChart, Area, PieChart, Pie, Cell
} from 'recharts';
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow
} from '@/components/ui/table';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  FileText, MessageSquare, AlertCircle,
  ArrowUpRight, CheckCircle2, Clock, Search
} from 'lucide-react';

// Antarmuka
interface Permohonan {
  id: number;
  no: number;
  notiket: string;
  pemohon: string;
  durasi: string;
  status_permohonan: string;
  created_at: string;
}

interface DashboardStats {
  totalRequests: number;
  pendingRequests: number;
  approvedRequests: number;
  rejectedRequests: number;
  activeChats: number;
  trend?: number;
}

export default function Beranda() {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats>({
    totalRequests: 0,
    pendingRequests: 0,
    approvedRequests: 0,
    rejectedRequests: 0,
    activeChats: 0
  });
  const [recentRequests, setRecentRequests] = useState<Permohonan[]>([]);
  const [loading, setLoading] = useState(true);
  const [systemStatus, setSystemStatus] = useState({
    whatsapp: false,
    rag: false,
    vectorCount: 0,
    scraperRunning: false
  });

  const [activityData, setActivityData] = useState<{ date: string; requests: number; chats: number }[]>([]);

  const statusData = [
    { name: 'Disetujui', value: stats.approvedRequests, color: '#22c55e' },
    { name: 'Pending', value: stats.pendingRequests, color: '#eab308' },
    { name: 'Ditolak', value: stats.rejectedRequests, color: '#ef4444' },
  ];

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Ambil semua permohonan untuk menghitung statistik (limit 1000 untuk dashboard)
        const response = await fetch('/api/permohonan?status=all&limit=1000');
        const responseData = await response.json();
        const allData: Permohonan[] = responseData.items || [];

        // Filter berdasarkan status (menggunakan kode status bahasa Inggris dari backend)
        const pending = allData.filter(p => p.status_permohonan === 'pending');
        const approved = allData.filter(p => p.status_permohonan === 'approved');
        const rejected = allData.filter(p => p.status_permohonan === 'rejected');

        // Statistik Chatbot
        let chatData = { configured: false, active_sessions: 0 };
        try {
          const chatRes = await fetch('/api/whatsapp/status');
          if (chatRes.ok) {
            chatData = await chatRes.json();
          }
        } catch (e) {
          console.warn("WhatsApp service unreachable", e);
        }

        // Status RAG
        let ragData = { status: 'offline', vector_count: 0 };
        try {
          const ragRes = await fetch('/api/chatbot/status');
          if (ragRes.ok) {
            ragData = await ragRes.json();
          }
        } catch (e) {
          console.warn("RAG service unreachable", e);
        }

        // Status Scraper
        let scraperData = { is_scraping: false };
        try {
          const scraperRes = await fetch('/api/scraping/status');
          if (scraperRes.ok) {
            scraperData = await scraperRes.json();
          }
        } catch (e) {
          console.warn("Scraper service unreachable", e);
        }

        // Data Grafik
        const chartRes = await fetch('/api/dashboard/activity');
        const chartData = await chartRes.json();
        setActivityData(chartData);

        setSystemStatus({
          whatsapp: chatData.configured,
          rag: ragData.status === 'ready',
          vectorCount: ragData.vector_count || 0,
          scraperRunning: scraperData.is_scraping
        });

        // Hitung Tren (Bulan Ini vs Bulan Lalu)
        const now = new Date();
        const currentMonth = now.getMonth();
        const currentYear = now.getFullYear();

        const lastMonthDate = new Date(now.getFullYear(), now.getMonth() - 1, 1);
        const lastMonth = lastMonthDate.getMonth();
        const lastMonthYear = lastMonthDate.getFullYear();

        const currentMonthRequests = allData.filter(p => {
          const date = new Date(p.created_at);
          return date.getMonth() === currentMonth && date.getFullYear() === currentYear;
        }).length;

        const lastMonthRequests = allData.filter(p => {
          const date = new Date(p.created_at);
          return date.getMonth() === lastMonth && date.getFullYear() === lastMonthYear;
        }).length;

        let trend = 0;
        if (lastMonthRequests > 0) {
          trend = ((currentMonthRequests - lastMonthRequests) / lastMonthRequests) * 100;
        } else if (currentMonthRequests > 0) {
          trend = 100; // Kenaikan 100% jika bulan lalu 0 dan bulan ini ada permohonan
        }

        setStats({
          totalRequests: allData.length,
          pendingRequests: pending.length,
          approvedRequests: approved.length,
          rejectedRequests: rejected.length,
          activeChats: chatData.active_sessions || 0,
          trend: Math.round(trend)
        });

        // Daftar terbaru (diurutkan berdasarkan ID desc)
        const sorted = [...allData]
          .sort((a, b) => b.id - a.id)
          .slice(0, 5);

        setRecentRequests(sorted);
      } catch (error) {
        console.error("Gagal mengambil data dashboard", error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const StatCard = ({ title, value, icon: Icon, description, className }: any) => (
    <Card className={className}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{loading ? "..." : value}</div>
        <p className="text-xs text-muted-foreground mt-1">
          {description}
        </p>
      </CardContent>
    </Card>
  );

  return (
    <div className="flex flex-col gap-6 p-8 bg-slate-50/50 min-h-screen">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">Dashboard Overview</h1>
          <p className="text-slate-500 mt-1">
            Selamat datang kembali, Admin PPID. Berikut ringkasan aktivitas hari ini.
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <Clock className="mr-2 h-4 w-4" />
            {new Date().toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </Button>
        </div>
      </div>

      {/* Grid KPI */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Permohonan Menunggu"
          value={stats.pendingRequests}
          icon={AlertCircle}
          description="Membutuhkan tindakan segera"
        />
        <StatCard
          title="Total Permohonan"
          value={stats.totalRequests}
          icon={FileText}
          description={`${stats.trend && stats.trend > 0 ? '+' : ''}${stats.trend || 0}% dari bulan lalu`}
        />
        <StatCard
          title="Sesi Chatbot Aktif"
          value={stats.activeChats}
          icon={MessageSquare}
          description="User berinteraksi saat ini"
        />
        <StatCard
          title="Informasi Terindeks"
          value={systemStatus.vectorCount}
          icon={Search}
          description="Basis Pengetahuan RAG"
        />
      </div>

      {/* Pemisahan Konten Utama */}
      <div className="grid gap-6 md:grid-cols-7">

        {/* Kolom Kiri: Grafik & Aktivitas */}
        <div className="col-span-4 flex flex-col gap-6">

          {/* Grafik Tren */}
          <Card>
            <CardHeader>
              <CardTitle>Tren Aktivitas</CardTitle>
              <CardDescription>Permohonan masuk vs Sesi Chatbot (30 Hari)</CardDescription>
            </CardHeader>
            <CardContent className="pl-2">
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={activityData}>
                  <defs>
                    <linearGradient id="colorChats" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.8} />
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorReqs" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.8} />
                      <stop offset="95%" stopColor="#f59e0b" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" />
                  <YAxis />
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <Tooltip />
                  <Legend />
                  <Area type="monotone" dataKey="chats" stroke="#3b82f6" fillOpacity={1} fill="url(#colorChats)" name="Chatbot" />
                  <Area type="monotone" dataKey="requests" stroke="#f59e0b" fillOpacity={1} fill="url(#colorReqs)" name="Permohonan" />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          {/* Tabel Permohonan Terbaru */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>Permohonan Terbaru</CardTitle>
                <CardDescription>5 permohonan terakhir yang masuk sistem</CardDescription>
              </div>
              <Button variant="ghost" size="sm" className="text-blue-600" onClick={() => navigate('/permohonan/riwayat')}>
                Lihat Semua
              </Button>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Pemohon</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Durasi</TableHead>
                    <TableHead className="text-right">Aksi</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {loading ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-8 text-muted-foreground">
                        Memuat data...
                      </TableCell>
                    </TableRow>
                  ) : recentRequests.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center py-8 text-muted-foreground">
                        Belum ada permohonan masuk
                      </TableCell>
                    </TableRow>
                  ) : (
                    recentRequests.map((req) => (
                      <TableRow key={req.id}>
                        <TableCell className="font-medium">
                          {req.pemohon}
                          <div className="text-xs text-muted-foreground">{req.notiket}</div>
                        </TableCell>
                        <TableCell>
                          <Badge variant={
                            req.status_permohonan === 'pending' ? 'outline' :
                              req.status_permohonan === 'approved' ? 'default' : 'destructive'
                          } className={
                            req.status_permohonan === 'pending' ? 'bg-amber-100 text-amber-700 border-amber-200' :
                              req.status_permohonan === 'approved' ? 'bg-green-100 text-green-700 border-green-200' : ''
                          }>
                            {req.status_permohonan.toUpperCase()}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-muted-foreground text-sm">{req.durasi}</TableCell>
                        <TableCell className="text-right">
                          <Button variant="ghost" size="sm" onClick={() => navigate(`/permohonan/detail/${req.id}`)}>
                            Detail
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>

        {/* Kolom Kanan: Wawasan & Status */}
        <div className="col-span-3 flex flex-col gap-6">

          {/* Distribusi Status */}
          <Card>
            <CardHeader>
              <CardTitle>Distribusi Status</CardTitle>
              <CardDescription>Proporsi status permohonan</CardDescription>
            </CardHeader>
            <CardContent className="flex justify-center">
              <div className="h-[200px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={statusData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={80}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {statusData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend verticalAlign="bottom" height={36} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          {/* Kesehatan Sistem */}
          <Card>
            <CardHeader>
              <CardTitle>Status Sistem</CardTitle>
              <CardDescription>Kesehatan infrastruktur chatbot</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-4">
              {/* Status WhatsApp */}
              <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border">
                <div className="flex items-center gap-3">
                  <div className={`h-2 w-2 rounded-full ${systemStatus.whatsapp ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                  <div className="flex flex-col">
                    <span className="text-sm font-medium">WhatsApp Webhook</span>
                    <span className="text-xs text-muted-foreground">
                      {systemStatus.whatsapp ? 'Online' : 'Offline'}
                    </span>
                  </div>
                </div>
                {systemStatus.whatsapp ? (
                  <CheckCircle2 className="h-4 w-4 text-green-500" />
                ) : (
                  <AlertCircle className="h-4 w-4 text-red-500" />
                )}
              </div>

              {/* Status Mesin RAG */}
              <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border">
                <div className="flex items-center gap-3">
                  <div className={`h-2 w-2 rounded-full ${systemStatus.rag ? 'bg-green-500' : 'bg-yellow-500'}`} />
                  <div className="flex flex-col">
                    <span className="text-sm font-medium">RAG Engine</span>
                    <span className="text-xs text-muted-foreground">
                      {systemStatus.rag ? 'Ready' : 'Initializing...'}
                    </span>
                  </div>
                </div>
                <CheckCircle2 className="h-4 w-4 text-green-500" />
              </div>

              {/* Status Scraper */}
              <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border">
                <div className="flex items-center gap-3">
                  <div className={`h-2 w-2 rounded-full ${systemStatus.scraperRunning ? 'bg-blue-500 animate-pulse' : 'bg-slate-400'}`} />
                  <div className="flex flex-col">
                    <span className="text-sm font-medium">Scraper Service</span>
                    <span className="text-xs text-muted-foreground">
                      {systemStatus.scraperRunning ? 'Running Now' : 'Idle'}
                    </span>
                  </div>
                </div>
                <Button variant="ghost" size="icon" className="h-6 w-6" onClick={() => navigate("/kelola-scraping")}>
                  <ArrowUpRight className="h-4 w-4" />
                </Button>
              </div>
            </CardContent>
          </Card>

        </div>
      </div>
    </div >
  );
}
