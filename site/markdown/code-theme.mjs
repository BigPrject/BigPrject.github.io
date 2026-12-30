/** Syntax colours drawn from the site palette: mostly ink, with three accents. */
import palette from '../../research/plotting/palette.json' with { type: 'json' };

const { ink, inkSecondary, accent, blue, violet, paperDeep } = palette.color;
const rule = (scope, foreground, fontStyle) => ({ scope, settings: { foreground, fontStyle } });

export const codeTheme = {
  name: 'notebook',
  type: 'light',
  colors: { 'editor.background': paperDeep, 'editor.foreground': ink },
  settings: [
    { settings: { foreground: ink, background: paperDeep } },
    rule(['comment', 'punctuation.definition.comment', 'string.quoted.docstring'], inkSecondary, 'italic'),
    rule(['keyword', 'storage', 'keyword.operator.logical.python'], accent),
    rule(['keyword.operator', 'punctuation'], inkSecondary),
    rule(['entity.name.function', 'support.function', 'meta.function-call.generic'], blue),
    rule(['constant.numeric', 'constant.language', 'string'], violet),
  ],
};
