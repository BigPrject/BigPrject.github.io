import { glob } from 'astro/loaders';
import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import type { Section } from './sections';

/** Only `title` and `date` are required, so that a short note is quick to publish. */
const schema = z.object({
  title: z.string(),
  date: z.coerce.date(),
  updated: z.coerce.date().optional(),
  /** One sentence, shown under the title and in the section index. */
  description: z.string().optional(),
  /** Topics, in lower case. A topic exists as soon as one entry uses it. */
  tags: z.array(z.string().regex(/^[a-z0-9]+([ -][a-z0-9]+)*$/, 'Use lower-case words')).default([]),
  /** Other entries, as "section/slug". The link appears on both pages. */
  related: z.array(z.string()).default([]),
  /** What the entry is about, such as a paper or a repository. */
  source: z.object({ label: z.string(), url: z.url() }).optional(),
}).strict(); // an unknown field is an error, so that a typo cannot pass unnoticed

/**
 * An entry is `<slug>/index.md(x)` with its own assets, or a lone `<slug>.md(x)`.
 * Published entries are in the folder of their section, at the top of the repository.
 * Drafts are in drafts/<section>, which Git ignores; only the development server reads
 * them, together with the style specimen.
 */
const patterns = (folder: string) => [`${folder}/*.{md,mdx}`, `${folder}/*/index.{md,mdx}`];
const unpublished = (name: Section) => [
  ...patterns(`drafts/${name}`),
  ...(name === 'writing' ? ['research/examples/specimen.md'] : []),
];
const section = (name: Section) =>
  defineCollection({
    loader: glob({
      base: '.',
      pattern: [...patterns(name), ...(import.meta.env.DEV ? unpublished(name) : [])],
      generateId: ({ entry }) => entry.replace(/(\/index)?\.mdx?$/, '').split('/').at(-1)!,
    }),
    schema,
  });

export const collections = {
  writing: section('writing'),
  notes: section('notes'),
  papers: section('papers'),
  projects: section('projects'),
};
