import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(dateStr: string): string {
  if (!dateStr) return 'N/A';
  try {
    return new Date(dateStr).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });
  } catch {
    return dateStr;
  }
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    open: 'badge-info',
    claimed: 'badge-warning',
    picked_up: 'badge-warning',
    delivered: 'badge-success',
    receipt_confirmed: 'badge-success',
    cancelled: 'badge-critical',
    disrupted: 'badge-critical',
    confirmed: 'badge-success',
    draft: 'badge-neutral',
    pending_confirmation: 'badge-warning',
    pending_approval: 'badge-warning',
    approved: 'badge-success',
    rejected: 'badge-critical',
    fulfilled: 'badge-success',
    partially_allocated: 'badge-info',
    fully_allocated: 'badge-success',
  };
  return map[status] || 'badge-neutral';
}

export function riskColor(risk: string): string {
  const map: Record<string, string> = {
    low: 'text-success',
    moderate: 'text-warning',
    high: 'text-orange-500',
    severe: 'text-critical',
  };
  return map[risk] || 'text-gray-400';
}
