/**
 * Create a draft:  npm run new -- <section> <slug> ["Title"] [--mdx]
 *
 * It is a folder in drafts/, which Git ignores, with a text, a bibliography and a
 * figure script. To publish it, move the folder to its section.
 */
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { sections as definitions } from '../sections.ts';

const sections = Object.keys(definitions);
const root = new URL('../../', import.meta.url);
const args = process.argv.slice(2);
const flags = new Set(args.filter((a) => a.startsWith('--')));
const [section, slug, title = slug] = args.filter((a) => !a.startsWith('--'));

const stop = (message) => {
  console.error(message);
  process.exit(1);
};
const usage = `Usage: npm run new -- <${sections.join('|')}> my-slug ["Title"] [--mdx]`;
if (!sections.includes(section) || !slug) stop(usage);
if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) stop('A slug has lowercase letters, digits and hyphens.');

const taken = ['', 'drafts/'].some((folder) =>
  ['', '.md', '.mdx'].some((ending) => existsSync(new URL(`${folder}${section}/${slug}${ending}`, root))),
);
if (taken) {
  stop(`${section}/${slug} already exists`);
}

const now = new Date();
const date = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map((n) => String(n).padStart(2, '0')).join('-');
const source = section === 'papers' ? '# source: { label: "Authors (year)", url: "https://arxiv.org/abs/..." }\n' : '';
const text = `---
title: ${JSON.stringify(title)}
date: ${date}
tags: []
${source}---

`;
const extension = flags.has('--mdx') ? 'mdx' : 'md';
const file = new URL(`drafts/${section}/${slug}/index.${extension}`, root);
mkdirSync(new URL('.', file), { recursive: true });
writeFileSync(file, text);

writeFileSync(new URL('references.bib', file), '');
writeFileSync(
  new URL('figures.py', file),
  `"""Figures for "${title.replaceAll('"', "'")}".   npm run figures -- ${slug}"""

from pathlib import Path

import numpy as np

from research.plotting import COLOR, direct_label, figure, save

OUT = Path(__file__).parent / "figures"
SEED = 0


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
`,
);
console.log(`Created ${decodeURIComponent(file.pathname)}\nPreview at /${section}/${slug}/`);
