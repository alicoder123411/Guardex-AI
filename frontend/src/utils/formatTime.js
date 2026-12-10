/**
 * Format a duration in seconds as HH:MM:SS or MM:SS.
 * @param {number|null|undefined} totalSeconds
 * @returns {string}
 */
export function formatDuration(totalSeconds) {
  if (totalSeconds === null || totalSeconds === undefined || Number.isNaN(Number(totalSeconds))) {
    return '--:--';
  }
  const secs = Math.max(0, Math.floor(Number(totalSeconds)));
  const h = Math.floor(secs / 3600);
  const m = Math.floor((secs % 3600) / 60);
  const s = secs % 60;
  const pad = (n) => String(n).padStart(2, '0');
  return h > 0 ? `${pad(h)}:${pad(m)}:${pad(s)}` : `${pad(m)}:${pad(s)}`;
}

/**
 * Format an ISO timestamp or Date to a readable local date-time string.
 * @param {string|Date|null|undefined} value
 * @returns {string}
 */
export function formatTimestamp(value) {
  if (!value) return '--';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '--';
  return date.toLocaleString();
}
