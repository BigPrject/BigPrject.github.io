/**
 * The sections of the archive, in menu order. They differ in purpose and maturity,
 * not in subject; topics are tags. Each key is a folder at the top of the repository and a
 * URL. On the live site, a section appears once it has a published entry. To add a section,
 * add it here, in content.config.ts and as a folder.
 */
export const sections = {
  writing: {
    title: 'Writing',
    entry: 'Article',
    description: 'Finished articles, written to be read from beginning to end.',
  },
  notes: {
    title: 'Research Notes',
    entry: 'Research note',
    description:
      'Preliminary findings, hypotheses and observations. These are working notes: some are incomplete, and some will turn out to be wrong.',
  },
  papers: {
    title: 'Paper Notes',
    entry: 'Paper note',
    description: 'Summaries, derivations and critiques of papers, and the connections between them.',
  },
  projects: {
    title: 'Projects',
    entry: 'Project',
    description: 'Implementations, experiments and interactive demonstrations.',
  },
} as const;

export type Section = keyof typeof sections;
