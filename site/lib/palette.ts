/** The palette shared with Matplotlib, as an object and as CSS custom properties. */
import palette from '../../research/plotting/palette.json';

export const color = palette.color;

const kebab = (name: string) => name.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`);

/** `:root { --paper: …; --ink: …; --ink-secondary: …; --blue: …; … }` */
export const paletteCss = `:root{${Object.entries(color)
  .map(([name, hex]) => `--${kebab(name)}:${hex}`)
  .join(';')}}`;
