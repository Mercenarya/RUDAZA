/**
 * UTF-8 BOM CSV Exporter & Russian Speech Synthesis Helpers
 */

export function cleanForCSV(text) {
  if (text === null || text === undefined) return '';
  let cleaned = String(text).replace(/<[^>]*>/g, ' ');
  cleaned = cleaned.replace(/\s+/g, ' ').trim();
  if (cleaned.includes('"') || cleaned.includes(',') || cleaned.includes('\n')) {
    cleaned = `"${cleaned.replace(/"/g, '""')}"`;
  }
  return cleaned;
}

export function downloadCSV(headers, rows, fileName) {
  let csvContent = '\uFEFF';
  csvContent += headers.map((h) => `"${String(h).replace(/"/g, '""')}"`).join(',') + '\r\n';

  rows.forEach((row) => {
    const rowLine = row
      .map((cell) => {
        const cellStr = String(cell ?? '');
        if (cellStr.startsWith('"') && cellStr.endsWith('"')) {
          return cellStr;
        }
        if (cellStr.includes(',') || cellStr.includes('"') || cellStr.includes('\n')) {
          return `"${cellStr.replace(/"/g, '""')}"`;
        }
        return cellStr;
      })
      .join(',');
    csvContent += rowLine + '\r\n';
  });

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.setAttribute('href', url);
  link.setAttribute('download', fileName);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function speakRussianText(text, rate = 0.86) {
  if (!text || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const utt = new SpeechSynthesisUtterance(text);
  utt.lang = 'ru-RU';
  utt.rate = rate;
  window.speechSynthesis.speak(utt);
}

