import { type CollectionEntry, getCollection } from 'astro:content';
import { type Section, sections } from '../sections';

export type Entry = CollectionEntry<Section>;

const sectionNames = Object.keys(sections) as Section[];

/** Anything outside its section's folder; loaded only by the development server. */
export const isDraft = (entry: Entry) => !entry.filePath?.startsWith(`${entry.collection}/`);

/** "section/slug": identifies an entry in `related`, and is its path on the site. */
export const pathOf = (entry: Entry) => `${entry.collection}/${entry.id}`;

async function everything(): Promise<Entry[]> {
  const collections = await Promise.all(sectionNames.map((name) => getCollection(name)));
  return collections.flat();
}

/** Entries, newest first. */
export async function getEntries(section?: Section): Promise<Entry[]> {
  const entries: Entry[] = section ? await getCollection(section) : await everything();
  return entries.sort(
    (a, b) =>
      b.data.date.valueOf() - a.data.date.valueOf() || a.data.title.localeCompare(b.data.title),
  );
}

/** The live site has only sections with a published entry; the development server has them all. */
export async function visibleSections(): Promise<Section[]> {
  if (import.meta.env.DEV) return sectionNames;
  const published = new Set((await everything()).map((entry) => entry.collection));
  return sectionNames.filter((name) => published.has(name));
}

/** Entries that this one names in `related`, and entries that name it. */
export async function getRelated(entry: Entry): Promise<Entry[]> {
  const all = await everything();
  const known = new Set(all.map(pathOf));
  const missing = entry.data.related.find((path) => !known.has(path));
  if (missing) {
    throw new Error(`${pathOf(entry)}: no entry "${missing}" (in \`related\`; is it still a draft?)`);
  }
  return all.filter(
    (other) =>
      pathOf(other) !== pathOf(entry) &&
      (entry.data.related.includes(pathOf(other)) || other.data.related.includes(pathOf(entry))),
  );
}

/** Every tag in use, alphabetically. */
export const tagsOf = (entries: Entry[]) => [...new Set(entries.flatMap((e) => e.data.tags))].sort();
export const tagPath = (tag: string) => `tags/${tag.replaceAll(' ', '-')}/`;

/** Dates are calendar days, so format them in UTC. */
export const formatDate = (date: Date, options: Intl.DateTimeFormatOptions = { dateStyle: 'long' }) =>
  date.toLocaleDateString('en-GB', { ...options, timeZone: 'UTC' });

/** Prefix a site-relative path with the deployment base. */
export const url = (path: string) => `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${path}`;
