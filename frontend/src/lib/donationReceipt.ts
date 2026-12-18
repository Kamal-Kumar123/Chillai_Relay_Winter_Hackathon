import emailjs from '@emailjs/browser';
import type { InventoryItem } from '../types';
import api from './api';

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

function emailJsConfigured(): boolean {
  return Boolean(
    import.meta.env.VITE_EMAILJS_PUBLIC_KEY &&
      import.meta.env.VITE_EMAILJS_SERVICE_ID &&
      import.meta.env.VITE_EMAILJS_TEMPLATE_ID,
  );
}

/** Direct send via EmailJS — no Outlook / mailto. */
export async function sendEmailReceipt(
  item: InventoryItem,
  toEmail: string,
): Promise<{ ok: boolean; message: string }> {
  const email = toEmail.trim();
  if (!email || !email.includes('@')) {
    return { ok: false, message: 'Enter a valid donor email.' };
  }
  if (!emailJsConfigured()) {
    return {
      ok: false,
      message:
        'EmailJS not configured. Set VITE_EMAILJS_PUBLIC_KEY, SERVICE_ID, TEMPLATE_ID in frontend/.env',
    };
  }

  const text = buildDonationReceiptText(item);
  try {
    await emailjs.send(
      import.meta.env.VITE_EMAILJS_SERVICE_ID,
      import.meta.env.VITE_EMAILJS_TEMPLATE_ID,
      {
        to_email: email,
        to_name: item.donor_name || 'Donor',
        from_name: 'Chillai Relay',
        subject: `Donation receipt ${item.inventory_id} — Chillai Relay`,
        message: text,
        receipt_id: item.inventory_id,
        donor_name: item.donor_name || '',
        centre_name: item.centre_name || item.organisation_id || '',
        location_name: item.location_name || '',
        items: `${item.total_accepted_quantity}× ${item.category.replace('_', ' ')} (${item.size}, ${item.condition})`,
      },
      { publicKey: import.meta.env.VITE_EMAILJS_PUBLIC_KEY },
    );
    return { ok: true, message: `Receipt emailed to ${email} (EmailJS).` };
  } catch (err: any) {
    const detail = err?.text || err?.message || 'EmailJS send failed';
    return { ok: false, message: String(detail) };
  }
}

/**
 * One-click SMS / WhatsApp via backend (no device SMS/Outlook app).
 * Prefer Fast2SMS / Twilio if configured; else EmailJS email fallback when email is set.
 */
export async function sendPhoneReceipt(
  item: InventoryItem,
  phone: string,
  email = '',
): Promise<{ ok: boolean; message: string; channel?: string }> {
  const phoneClean = phone.replace(/[^\d+]/g, '');
  if (!phoneClean || phoneClean.replace(/\D/g, '').length < 10) {
    return { ok: false, message: 'Enter a valid donor phone (10+ digits).' };
  }

  try {
    const res = await api.post<{
      ok: boolean;
      message: string;
      channel?: string;
    }>('/inventory/receipt/share', {
      channel: 'whatsapp_sms',
      phone: phoneClean,
      email: email.trim() || undefined,
      receipt: {
        inventory_id: item.inventory_id,
        donor_name: item.donor_name || '',
        centre_name: item.centre_name || item.organisation_id || '',
        location_name: item.location_name || '',
        category: item.category,
        size: item.size,
        condition: item.condition,
        total_accepted_quantity: item.total_accepted_quantity,
        created_at: item.created_at,
        text: buildDonationReceiptText(item),
      },
    });
    return { ok: !!res.ok, message: res.message, channel: res.channel };
  } catch (err: any) {
    return { ok: false, message: err?.message || 'Share failed' };
  }
}

export async function copyReceiptText(item: InventoryItem): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(buildDonationReceiptText(item));
    return true;
  } catch {
    return false;
  }
}
