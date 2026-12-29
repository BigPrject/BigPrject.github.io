import { fileURLToPath } from 'node:url';
import mdx from '@astrojs/mdx';
import { unified } from '@astrojs/markdown-remark';
import { defineConfig } from 'astro/config';
import rehypeKatex from 'rehype-katex';
import remarkMath from 'remark-math';
import { codeTheme } from './site/markdown/code-theme.mjs';
import { macros } from './site/markdown/macros.mjs';
import {
  rehypeBibliography, rehypeStrictMath, remarkBlocks, remarkScholarly,
} from './site/markdown/scholarly.mjs';

export default defineConfig({
  // Writing lives at the top of the repository; the code that renders it is in site/.
  srcDir: './site',
  publicDir: './site/public',
  site: 'https://bellamyjohn.com',
  // Addresses from the previous website
  redirects: { '/currently.html': '/about/', '/letter.html': '/letter/' },
  integrations: [mdx()], // .mdx inherits the markdown configuration below
  // So that an entry can import a component from drafts/ or from its section alike
  vite: { resolve: { alias: { '@components': fileURLToPath(new URL('./site/components', import.meta.url)) } } },
  devToolbar: { enabled: false },
  markdown: {
    shikiConfig: { theme: codeTheme },
    processor: unified({
      remarkPlugins: [remarkMath, remarkBlocks, remarkScholarly],
      rehypePlugins: [rehypeBibliography, [rehypeKatex, { macros }], rehypeStrictMath],
      remarkRehype: { footnoteLabel: 'Notes', footnoteLabelProperties: {} },
    }),
  },
});
