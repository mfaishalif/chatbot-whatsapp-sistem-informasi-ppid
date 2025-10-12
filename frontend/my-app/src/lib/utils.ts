/**
 * File: frontend/my-app/src/lib/utils.ts
 * Deskripsi: Fungsi utilitas umum untuk aplikasi, termasuk penggabungan class CSS.
 */
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
