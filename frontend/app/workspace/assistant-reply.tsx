import type { ReactNode } from "react";

// Atlas uses a small Markdown vocabulary. Build React elements so streamed
// content can be formatted without interpreting raw HTML.
const inlineToken = /\\([\\`*_\[\]])|`([^`\n]+)`|(?<!!)\[([^\]\n]+)\]\(([^\s()]+(?:\([^\s()]*\)[^\s()]*)*)\)|\*\*(?=\S)([^*\n]+?)\*\*|\b__(?=\S)([^_\n]+?)__\b|\*(?=\S)([^*\n]+?)\*|\b_(?=\S)([^_\n]+?)_\b/g;

function inline(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  let offset = 0;

  for (const match of text.matchAll(inlineToken)) {
    const [token, escaped, code, label, href, bold, boldUnderline, emphasis, emphasisUnderline] = match;
    const key = match.index;
    nodes.push(text.slice(offset, key));
    offset = key + token.length;

    if (escaped) nodes.push(escaped);
    else if (code) nodes.push(<code key={key}>{code}</code>);
    else if (label) {
      const safeUrl = /^https?:\/\//i.test(href) && URL.canParse(href) ? new URL(href) : null;
      const linkText = inline(label);
      nodes.push(safeUrl ? (
        <a key={key} href={safeUrl.href} target="_blank" rel="noreferrer">{linkText}</a>
      ) : <span key={key}>{linkText}</span>);
    } else if (bold || boldUnderline) nodes.push(<strong key={key}>{bold || boldUnderline}</strong>);
    else nodes.push(<em key={key}>{emphasis || emphasisUnderline}</em>);
  }

  nodes.push(text.slice(offset));
  return nodes;
}

const heading = /^ {0,3}(#{1,6})[ \t]+(.+)/;
const listItem = /^ {0,3}([-+*]|\d{1,9}[.)])[ \t]+(.+)/;
const quote = /^ {0,3}>[ \t]?/;
const fence = /^ {0,3}(`{3,}|~{3,})/;

function blocks(text: string) {
  const lines = text.split(/\r?\n/);
  const content: ReactNode[] = [];
  let index = 0;

  while (index < lines.length) {
    const start = index;
    const line = lines[index++];
    if (!line.trim()) continue;

    const title = heading.exec(line);
    const item = listItem.exec(line);
    const openFence = fence.exec(line);

    if (title) {
      const Title = title[1].length === 1 ? "h3" : "h4";
      content.push(<Title key={start}>{inline(title[2].replace(/\s+#+\s*$/, ""))}</Title>);
    } else if (item) {
      const ordered = /^\d/.test(item[1]);
      const items = [<li key={start}>{inline(item[2])}</li>];
      for (let next = listItem.exec(lines[index] ?? ""); next && /^\d/.test(next[1]) === ordered; next = listItem.exec(lines[index] ?? "")) {
        items.push(<li key={index++}>{inline(next[2])}</li>);
      }
      content.push(ordered ? <ol key={start} start={parseInt(item[1], 10)}>{items}</ol> : <ul key={start}>{items}</ul>);
    } else if (openFence) {
      const marker = openFence[1];
      const close = new RegExp(`^ {0,3}${marker[0]}{${marker.length},}\\s*$`);
      const code: string[] = [];
      while (index < lines.length && !close.test(lines[index])) code.push(lines[index++]);
      if (index < lines.length) index++;
      content.push(<pre key={start}><code>{code.join("\n")}</code></pre>);
    } else if (quote.test(line)) {
      const quoted = [line.replace(quote, "")];
      while (index < lines.length && quote.test(lines[index])) quoted.push(lines[index++].replace(quote, ""));
      content.push(<blockquote key={start}>{inline(quoted.join("\n"))}</blockquote>);
    } else {
      const paragraph = [line];
      while (index < lines.length && lines[index].trim() && ![heading, listItem, quote, fence].some((pattern) => pattern.test(lines[index]))) {
        paragraph.push(lines[index++]);
      }
      content.push(<p key={start}>{inline(paragraph.join("\n"))}</p>);
    }
  }

  return content;
}

export default function AssistantReply({ text }: { text: string }) {
  return (
    <div className="workspace-message workspace-markdown">
      <span className="sr-only">Atlas: </span>
      {blocks(text)}
    </div>
  );
}
