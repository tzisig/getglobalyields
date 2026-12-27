// Extract FAQ question/answer pairs from an article body when the article
// already contains a visible FAQ section but no schema.faq frontmatter.
// Format in articles: a "## FAQ" or "## Frequently Asked Questions" heading,
// then bold questions followed by answer paragraphs.
export function parseFaqFromBody(body: string | undefined): { question: string; answer: string }[] {
  if (!body) return [];
  const heading = body.match(/^##\s+(?:FAQ|Frequently Asked Questions)\s*$/im);
  if (!heading || heading.index === undefined) return [];
  const rest = body.slice(heading.index + heading[0].length);
  const end = rest.search(/^##\s+/m);
  const section = end === -1 ? rest : rest.slice(0, end);

  const strip = (s: string) =>
    s
      .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
      .replace(/\*\*([^*]+)\*\*/g, '$1')
      .replace(/\s+/g, ' ')
      .trim();

  const items: { question: string; answer: string }[] = [];
  const blocks = section.split(/^\*\*(.+?)\*\*\s*$/m);
  // blocks: [pre, question1, answer1, question2, answer2, ...]
  for (let i = 1; i + 1 < blocks.length && items.length < 10; i += 2) {
    const question = strip(blocks[i]);
    const answer = strip(blocks[i + 1]);
    if (question.length >= 10 && answer.length >= 20) {
      items.push({ question, answer });
    }
  }
  return items;
}
