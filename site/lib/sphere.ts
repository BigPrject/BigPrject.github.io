/** The cosine T between independent, uniform unit vectors in R^d (d >= 3). */

/** Density of T at t, relative to its maximum at t = 0. */
export const relativeDensity = (t: number, d: number) => (1 - t * t) ** ((d - 3) / 2);

/**
 * P(|T| >= c). Since the angle has density proportional to sin^(d-2), this is a
 * ratio of two smooth integrals, evaluated with Simpson's rule.
 */
export function tailProbability(c: number, d: number, steps = 2000) {
  const integrate = (to: number) => {
    const h = to / steps;
    let sum = 0;
    for (let i = 0; i <= steps; i++) {
      const weight = i === 0 || i === steps ? 1 : i % 2 ? 4 : 2;
      sum += weight * Math.sin(i * h) ** (d - 2);
    }
    return (sum * h) / 3;
  };
  return integrate(Math.acos(Math.min(1, Math.abs(c)))) / integrate(Math.PI / 2);
}
