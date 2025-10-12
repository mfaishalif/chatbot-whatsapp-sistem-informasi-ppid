/**
 * File: frontend/my-app/src/components/ui/skeleton.tsx
 * Deskripsi: Komponen Skeleton untuk menampilkan placeholder saat memuat konten.
 */
import { cn } from "@/lib/utils"

function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="skeleton"
      className={cn("bg-accent animate-pulse rounded-md", className)}
      {...props}
    />
  )
}

export { Skeleton }
