/** Helpers for interactive figures: a few lines of DOM, in place of a library. */

/** Set several attributes at once. */
export function attrs(node: Element, values: Record<string, string | number>) {
  for (const [name, value] of Object.entries(values)) node.setAttribute(name, String(value));
}

/** An SVG path through `points`. */
export const path = (points: [number, number][]) =>
  points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(2)} ${y.toFixed(2)}`).join('');

/**
 * Make `handle` draggable. `move` receives the pointer in the SVG's own viewBox
 * coordinates, so the calculation is independent of the size on the page.
 */
export function draggable(svg: SVGSVGElement, handle: SVGElement, move: (x: number, y: number) => void) {
  handle.addEventListener('pointerdown', (event) => {
    handle.setPointerCapture(event.pointerId);
    event.preventDefault();
    (handle as unknown as HTMLElement).focus({ preventScroll: true });
  });
  handle.addEventListener('pointermove', (event) => {
    if (!handle.hasPointerCapture(event.pointerId)) return;
    const matrix = svg.getScreenCTM();
    if (!matrix) return;
    const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
    move(point.x, point.y);
  });
}
