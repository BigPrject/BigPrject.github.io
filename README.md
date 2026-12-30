# Research archive

A personal archive of scientific work at every stage, from passing observations to finished
articles. Entries are Markdown; figures are Python; pages ship almost no JavaScript.

## Set up

You need [uv](https://docs.astral.sh/uv/) and any recent Node with npm. Everything else is
local to this folder.

```sh
npm install     # Astro, KaTeX, and a project-local copy of Node
uv sync         # Python environment in .venv
```

Astro requires a newer Node than many machines have, so the `node` package pins one inside
`node_modules`. `npm run …` uses it automatically. Calling `node_modules/.bin/astro`
directly does not; use `npm exec astro …` instead. If npm itself runs on an old Node it prints
`EBADENGINE` warnings and may skip native binaries; `scripts/ensure-install.mjs` detects this
and completes the installation, so the warnings can be ignored.

## Commands

| Command | Effect |
| --- | --- |
| `npm run dev` | Preview at <http://localhost:4321>, with drafts and live reload |
| `npm run new -- notes my-slug "Title"` | Create a draft in a section: `writing`, `notes`, `papers` or `projects` |
| `npm run figures` | Regenerate every figure |
| `npm run figures -- my-slug` | Regenerate one entry's figures (`examples` for the reference set) |
| `npm run check` | Type-check |
| `npm run build` | Build the static site into `dist/` |
| `npm run preview` | Serve `dist/` |

## Sections

Sections differ in purpose and maturity, not in subject.

| Section | Folder and URL | Put here |
| --- | --- | --- |
| About | `about.md` | Who you are, interests, contact |
| Writing | `writing` | Finished articles that stand on their own |
| Research Notes | `notes` | Observations, hypotheses, partial or negative results, ongoing work |
| Paper Notes | `papers` | Summaries, derivations and critiques of what you read |
| Projects | `projects` | Implementations, experiments, demonstrations |

If you hesitate between Writing and Research Notes, choose Research Notes. An entry can move
later. The home page lists everything by date, and all indexes update themselves. A section joins
the menu when its first entry is published; until then only the development server shows it.

## Write and publish

`npm run new -- <section> my-slug "Title"` creates a draft. Every entry is a folder that contains
everything it needs:

```
drafts/notes/my-slug/
├── index.md          the text (index.mdx if it embeds components)
├── references.bib    its bibliography
├── figures.py        its experiments and figures
└── figures/          generated files
```

A short note may leave the last three unused, or be a single file, `notes/my-slug.md`.

1. `npm run new -- notes my-slug "Title"`, then `npm run dev`. Add `--mdx` for interactive
   figures.
2. Write in `index.md`. Mark intended figures in prose or as `:::figure` blocks.
3. Write one function per figure in `figures.py`, then `npm run figures -- my-slug`.
4. When it is ready, move the folder and push:

   ```sh
   mv drafts/notes/my-slug notes/
   npm run build
   git add --all && git commit -m "Add my-slug" && git push
   ```

**Drafts exist only on this computer.** This repository is public, so Git ignores `drafts`.
Drafts appear in `npm run dev` and never in a build. Nothing backs them up: include this folder
in Time Machine or another backup, and never run `git clean -x`.

When a note matures into an article, move its folder to `writing/`. Its address then changes,
and the build reports any `related` entry left behind.

### Header fields

Only `title` and `date` are required.

| Field | Meaning |
| --- | --- |
| `description` | One sentence, shown under the title and in the section index |
| `tags: [geometry, probability]` | Topics, in lower case. A topic page exists once a tag is used |
| `related: [notes/rms-cosine]` | Links two entries. Write it in one; it appears on both |
| `source: { label: "Ball (1997)", url: "https://…" }` | The paper or repository the entry is about |
| `updated` | Date of the last substantial revision |

The [specimen](research/examples/specimen.md) shows every element and is visible at
`/writing/specimen/` while the development server runs.

### Syntax

Standard Markdown, with GitHub tables and `[^footnotes]`, plus:

| To write | Use |
| --- | --- |
| A link to another entry | `[text](../../writing/my-slug/)`, relative to the page |
| Inline and display math | `$x$` and `$$ … $$` |
| A numbered equation | `\label{eq:name}` inside `$$ … $$` |
| A citation | `[@key]` → (Ball, 1997); `@key` → Ball (1997); `[@key, p. 5]` |
| A cross-reference | `@fig:name`, `@tbl:name`, `@eq:name`, `@thm:name`, `@sec:heading-slug` |

Blocks open with `:::` and close with `:::`. Title and identifier are optional.

```md
:::theorem[Concentration]{#thm:tail}
Statement, with $math$.
:::

:::proof
Argument.
:::

:::figure{#fig:density .wide}
![Alternative text that describes the image.](./figures/density.svg)

**Claim made by the figure.** Caption, with $math$, @eq:name and [@key].
:::
```

- Theorem-like blocks: `theorem`, `lemma`, `proposition`, `corollary`, `definition`,
  `example`, `remark`. They share one counter. Their identifiers begin with `thm:`, `lem:`,
  `prop:`, `cor:`, `def:`, `ex:` and `rem:`.
- `figure` and `table`: paragraphs become the caption; everything else is the body. `.wide`
  extends the block from 640 to 920 px.
- Equation references print only the number, "(3)".
- TeX macros such as `\R`, `\E`, `\norm{x}` are defined in `site/markdown/macros.mjs`.

A dangling reference, unknown citation key or `related` entry, duplicate identifier or TeX
error stops the build and names the file. After editing only `references.bib`, save the article or restart
the server, because rendered Markdown is cached. The same goes for `palette.json`, which also
colours code.

While a section is empty, Astro warns that its collection "does not exist or is empty". That is
harmless and stops with the first entry.

### Interactive figures

In an `.mdx` entry, import a component and place it in a figure block:

```mdx
import CosineSimilarity from '@components/interactive/CosineSimilarity.astro';

:::figure{#fig:cosine}
<CosineSimilarity />

**Title.** Caption.
:::
```

MDX treats `{` and `<` in prose as code; inside `$math$` they are safe.

## Layout

```
about.md               the About page
writing/ notes/        published entries, one folder each
papers/ projects/
drafts/                unpublished entries, in the same four sections; not in Git
research/plotting/     Matplotlib theme, palette.json, utilities
research/diagrams/     diagram primitives
research/examples/     reference figures and the style specimen
site/                  everything that turns the above into a website
  site.ts              title, description, author
  sections.ts          names and descriptions of the sections
  components/          menu, index list, interactive figures
  markdown/            the scholarly syntax above, TeX macros, code colours
  pages/ layouts/      routes and templates
  styles/ lib/         stylesheets and helpers
  scripts/             figure runner, entry scaffold, install check
  public/              domain and favicon
```

The remaining files at the top configure tools that look for them there.

## Hosting

Pushing to `main` runs `.github/workflows/deploy.yml`, which builds the site and publishes it at
<https://bellamyjohn.com> through GitHub Pages. The Actions tab shows whether it worked. Python
does not run there, so commit regenerated figures.

## Licences

`research/plotting/vlag.json` is the `vlag` table from seaborn (BSD-3-Clause). Crameri's colour maps come from `cmcrameri`.
