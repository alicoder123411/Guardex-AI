/**
 * Format a speed measurement in metres per second (m/s).
 * Returns a placeholder when no valid measurement is available.
 * @param {number|null|undefined} speedMps
 * @param {number} decimals
 * @returns {string}
 */
export function formatSpeed(speedMps, decimals = 2) {
  if (speedMps === null || speedMps === undefined || Number.isNaN(Number(speedMps))) {
    return '-- m/s';
  }
  return `${Number(speedMps).toFixed(decimals)} m/s`;
}
