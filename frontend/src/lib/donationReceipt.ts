import type { InventoryItem } from '../types';

/** Plain-text donation receipt for email / SMS / WhatsApp / clipboard. */
export function buildDonationReceiptText(item: InventoryItem): string {
  const lines = [
    'Chillai Relay — Donation Receipt',
    '--------------------------------',
    `Receipt ID: ${item.inventory_id}`,
    item.donor_name ? `Donor: ${item.donor_name}` : null,
    `Centre: ${item.centre_name || item.organisation_id}`,
    `Location: ${item.location_name || '—'}`,
    `Items: ${item.total_accepted_quantity}× ${item.category.replace('_', ' ')} (${item.size}, ${item.condition})`,
    `Recorded: ${item.created_at}`,
    '',
    'Thank you for supporting Kashmir winter relief.',
  ];
  return lines.filter((l) => l !== null).join('\n');
}

export function openEmailReceipt(item: InventoryItem, toEmail = '') {
  const subject = encodeURIComponent(`Donation receipt ${item.inventory_id} — Chillai Relay`);
  const body = encodeURIComponent(buildDonationReceiptText(item));
  const to = toEmail ? encodeURIComponent(toEmail) : '';
  window.location.href = `mailto:${to}?subject=${subject}&body=${body}`;
}

export function openSmsReceipt(item: InventoryItem, phone = '') {
  const body = encodeURIComponent(buildDonationReceiptText(item));
  // sms: URI — works on mobile; desktop may no-op
  const phonePart = phone.replace(/[^\d+]/g, '');
  window.location.href = `sms:${phonePart}?&body=${body}`;
}

export async function copyReceiptText(item: InventoryItem): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(buildDonationReceiptText(item));
    return true;
  } catch {
    return false;
  }
}
