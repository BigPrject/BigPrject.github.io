/**
 * Scholarly Markdown: numbered figures, equations and theorems, cross-references
 * and bibliographies, for both .md and .mdx. The syntax is documented in README.md.
 *
 * Anything unresolved (a dangling reference, a missing citation key, invalid TeX)
 * fails the build with a file and line, rather than reaching the page.
 */
import { existsSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import GithubSlugger from 'github-slugger';
import { directiveFromMarkdown } from 'mdast-util-directive';
import { toString } from 'mdast-util-to-string';
import { directive } from 'micromark-extension-directive';
import rehypeCitation from 'rehype-citation';
import { SKIP, visit } from 'unist-util-visit';

/** Theorem-like environments share one counter, as is usual in papers. */
const THEOREMS = {
  theorem: 'Theorem',
  lemma: 'Lemma',
  proposition: 'Proposition',
  corollary: 'Corollary',
  definition: 'Definition',
  example: 'Example',
  remark: 'Remark',
};
const FLOATS = { figure: 'Figure', table: 'Table' };
const REFERENCE = /@((?:fig|tbl|eq|sec|thm|lem|prop|cor|def|ex|rem):[\w-]*\w)/g;

const text = (value) => ({ type: 'text', value });
const element = (tag, className, children, properties = {}) => ({
  type: 'scholarly',
  data: { hName: tag, hProperties: { ...(className && { className }), ...properties } },
  children,
});

/**
 * Enable `:::name[Title]{#id .class}` blocks. Only the container form is enabled:
 * remark-directive would also claim inline colons, as in "a ratio of a:b".
 */
export function remarkBlocks() {
  const data = this.data();
  (data.micromarkExtensions ??= []).push({ flow: { 58: [directive().flow[58][0]] } });
  (data.fromMarkdownExtensions ??= []).push(directiveFromMarkdown());
}

export function remarkScholarly() {
  return (tree, file) => {
    const targets = new Map();
    const counts = { equation: 0, theorem: 0, figure: 0, table: 0 };
    const register = (id, label, node) => {
      if (!id) return;
      if (targets.has(id)) file.fail(`Duplicate identifier "${id}"`, node, 'scholarly:id');
      targets.set(id, label);
    };

    // Section targets: the same slugs that Astro gives headings.
    const slugger = new GithubSlugger();
    visit(tree, 'heading', (node) => {
      const title = toString(node);
      const slug = slugger.slug(title);
      node.data = { ...node.data, hProperties: { ...node.data?.hProperties, id: slug } };
      targets.set(`sec:${slug}`, title);
    });

    visit(tree, (node, index, parent) => {
      if (node.type === 'paragraph' && isDisplayMath(node, file)) {
        parent.children[index] = displayMath(node.children[0].value, node.position);
        return index; // visit the replacement
      }
      if (node.type === 'math') {
        parent.children[index] = equation(node, counts, register);
        return [SKIP, index + 1];
      }
      if (node.type !== 'containerDirective') return;
      if (node.name in THEOREMS) theorem(node, counts, register);
      else if (node.name === 'proof') proof(node);
      else if (node.name in FLOATS) float(node, counts, register, dirname(file.path));
      else file.fail(`Unknown block ":::${node.name}"`, node, 'scholarly:block');
    });

    visit(tree, 'text', (node, index, parent) => {
      const children = [];
      let end = 0;
      for (const match of node.value.matchAll(REFERENCE)) {
        const id = match[1];
        if (!targets.has(id)) file.fail(`Unresolved reference "@${id}"`, node, 'scholarly:ref');
        const href = `#${id.startsWith('sec:') ? id.slice(4) : id}`;
        children.push(text(node.value.slice(end, match.index)));
        children.push({
          type: 'link',
          url: href,
          data: { hProperties: { className: ['ref'] } },
          children: [text(targets.get(id))],
        });
        end = match.index + match[0].length;
      }
      if (!children.length) return;
      children.push(text(node.value.slice(end)));
      parent.children.splice(index, 1, ...children);
      return [SKIP, index + children.length];
    });
  };
}

/** `$$…$$` alone in a paragraph is display math, even when written on one line. */
function isDisplayMath(node, file) {
  const [only] = node.children;
  if (node.children.length !== 1 || only.type !== 'inlineMath') return false;
  return String(file.value).startsWith('$$', only.position?.start.offset);
}

function displayMath(value, position) {
  const code = {
    type: 'element',
    tagName: 'code',
    properties: { className: ['language-math', 'math-display'] },
    children: [text(value)],
  };
  return { type: 'math', value, position, data: { hName: 'pre', hChildren: [code] } };
}

/** Number an equation if, and only if, it carries a \label. */
function equation(node, counts, register) {
  const label = node.value.match(/\\label\{([^}]+)\}/)?.[1];
  let { value } = node;
  if (label) {
    const number = ++counts.equation;
    register(label, `(${number})`, node);
    value = `${value.replace(/\s*\\label\{[^}]+\}/, '')}\\tag{${number}}`;
  }
  return element('div', ['equation'], [displayMath(value, node.position)], label && { id: label });
}

function theorem(node, counts, register) {
  const label = `${THEOREMS[node.name]} ${++counts.theorem}`;
  const { id } = node.attributes;
  register(id, label, node);
  const title = takeTitle(node);
  const head = [element('span', ['env-label'], [text(label)])];
  if (title) head.push(text(' '), element('span', ['env-title'], [text('('), ...title, text(')')]));
  runIn(node, element('span', ['env-head'], [...head, text('.')]));
  node.data = { hName: 'div', hProperties: { id, className: ['env', `env-${node.name}`] } };
}

function proof(node) {
  const title = takeTitle(node) ?? [text('Proof')];
  runIn(node, element('span', ['env-head'], [...title, text('.')]));
  const mark = element('span', ['qed'], [], { role: 'img', ariaLabel: 'End of proof' });
  const last = node.children.at(-1);
  if (last.type === 'paragraph') last.children.push(text(' '), mark);
  else node.children.push({ type: 'paragraph', children: [mark] });
  node.data = { hName: 'div', hProperties: { className: ['env', 'env-proof'] } };
}

/** Paragraphs of a figure or table are its caption; everything else is its body. */
function float(node, counts, register, directory) {
  const label = `${FLOATS[node.name]} ${++counts[node.name]}`;
  const { id, class: classes } = node.attributes;
  register(id, label, node);
  const body = [];
  const caption = [];
  for (const child of node.children) {
    if (child.type !== 'paragraph') body.push(child);
    else if (isImages(child)) {
      const images = child.children.filter((c) => c.type === 'image');
      images.forEach((image) => setPrintSize(image, directory));
      body.push(...images);
    }
    else caption.push(child);
  }
  if (caption.length) {
    const head = element('span', ['caption-label'], [text(`${label}.`)]);
    caption[0].children.unshift(head, text(' '));
  }
  const bodyNode = element('div', ['float-body'], body);
  const captionNode = element('figcaption', undefined, caption);
  node.children = node.name === 'table' ? [captionNode, bodyNode] : [bodyNode, captionNode];
  const className = ['float', `float-${node.name}`, ...(classes?.split(' ') ?? [])];
  node.data = { hName: 'figure', hProperties: { id, className } };
}

/**
 * Show a PNG at the physical size recorded in its header, as browsers already do
 * for SVG. A heatmap saved at 288 dpi then has the same label size as other figures.
 */
function setPrintSize(image, directory) {
  const path = resolve(directory, decodeURI(image.url));
  if (!path.endsWith('.png') || !existsSync(path)) return;
  const bytes = readFileSync(path);
  const at = bytes.indexOf('pHYs');
  if (at < 0) return;
  const pixelsPerInch = bytes.readUInt32BE(at + 4) * 0.0254;
  const width = Math.round((bytes.readUInt32BE(16) / pixelsPerInch) * 96);
  image.data = { hProperties: { style: `width:${width}px` } };
}

const isImages = (paragraph) =>
  paragraph.children.every((c) => c.type === 'image' || (c.type === 'text' && !c.value.trim()));

function takeTitle(node) {
  if (!node.children[0]?.data?.directiveLabel) return undefined;
  return node.children.shift().children;
}

function runIn(node, head) {
  if (node.children[0]?.type !== 'paragraph') {
    node.children.unshift({ type: 'paragraph', children: [] });
  }
  node.children[0].children.unshift(head, text(' '));
}

/** Resolve [@key] against the references.bib that sits next to the article. */
export function rehypeBibliography() {
  return async (tree, file) => {
    const path = dirname(file.path);
    if (existsSync(`${path}/references.bib`)) {
      const cite = rehypeCitation({ path, bibliography: 'references.bib', csl: 'apa', linkCitations: true });
      await cite(tree, file);
    }
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName === 'code' || node.tagName === 'pre') return SKIP;
      if (node.properties.id === 'refs' && parent.children[index - 1]?.properties?.id !== 'references') {
        const heading = { type: 'element', tagName: 'h2', properties: { id: 'references' }, children: [text('References')] };
        parent.children.splice(index, 0, heading);
        return index + 1; // visit #refs again, now for its entries
      }
      if (node.properties.className?.includes('csl-entry')) {
        linkUrl(node);
        return SKIP;
      }
      const broken = node.children.find((c) => c.type === 'text' && /\[-?@[\p{L}\d]/u.test(c.value));
      if (broken) {
        file.fail(
          `Unresolved citation in "${broken.value.trim().slice(0, 80)}". Check references.bib; ` +
            'citations also cannot sit inside emphasis, links or headings.',
          node, 'scholarly:cite',
        );
      }
    });
  };
}

/** Turn the DOI or URL that ends a bibliography entry into a link. */
function linkUrl(entry) {
  const last = entry.children.at(-1);
  const match = last?.type === 'text' && last.value.match(/https?:\/\/\S+/);
  if (!match) return;
  last.value = last.value.slice(0, match.index);
  entry.children.push({ type: 'element', tagName: 'a', properties: { href: match[0] }, children: [text(match[0])] });
}

/** rehype-katex downgrades invalid TeX to a warning; make it an error. */
export function rehypeStrictMath() {
  return (_tree, file) => {
    const problem = file.messages.find((m) => m.source === 'rehype-katex');
    if (problem) file.fail(problem.cause?.message ?? problem.reason, problem.place, 'scholarly:math');
  };
}
