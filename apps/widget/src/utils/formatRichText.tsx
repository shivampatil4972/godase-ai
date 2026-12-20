import React from "react";

function renderInlineFormatting(text: string): React.ReactNode[] {
  const tokens: React.ReactNode[] = [];
  const regex = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let lastIndex = 0;
  let match: RegExpExecArray | null;

  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      tokens.push(text.slice(lastIndex, match.index));
    }
    const token = match[0];
    if (token.startsWith("**") && token.endsWith("**")) {
      tokens.push(
        <strong key={`${match.index}-b`} className="font-semibold text-inherit">
          {token.slice(2, -2)}
        </strong>
      );
    } else if (token.startsWith("`") && token.endsWith("`")) {
      tokens.push(
        <code
          key={`${match.index}-c`}
          className="rounded bg-[#E6F5F7] px-1 py-0.5 font-mono text-[11.5px] text-[#005B69]"
        >
          {token.slice(1, -1)}
        </code>
      );
    }
    lastIndex = match.index + token.length;
  }

  if (lastIndex < text.length) {
    tokens.push(text.slice(lastIndex));
  }
  return tokens;
}

export function formatRichText(content: string): React.ReactNode {
  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const blocks: React.ReactNode[] = [];
  let listItems: string[] = [];
  let listType: "ul" | "ol" | null = null;
  let paraLines: string[] = [];

  const flushPara = (keyPrefix: string) => {
    if (paraLines.length === 0) return;
    blocks.push(
      <p key={keyPrefix} className="leading-[1.55]">
        {paraLines.map((line, i) => (
          <React.Fragment key={i}>
            {i > 0 && <br />}
            {renderInlineFormatting(line)}
          </React.Fragment>
        ))}
      </p>
    );
    paraLines = [];
  };

  const flushList = (keyPrefix: string) => {
    if (listItems.length === 0 || !listType) return;
    if (listType === "ul") {
      blocks.push(
        <ul key={keyPrefix} className="my-1 list-disc space-y-1 pl-4.5">
          {listItems.map((item, idx) => (
            <li key={idx} className="leading-[1.45]">
              {renderInlineFormatting(item)}
            </li>
          ))}
        </ul>
      );
    } else {
      blocks.push(
        <ol key={keyPrefix} className="my-1 list-decimal space-y-1 pl-4.5">
          {listItems.map((item, idx) => (
            <li key={idx} className="leading-[1.45]">
              {renderInlineFormatting(item)}
            </li>
          ))}
        </ol>
      );
    }
    listItems = [];
    listType = null;
  };

  lines.forEach((rawLine, idx) => {
    const trimmed = rawLine.trim();
    const bulletMatch = /^[-*•]\s+(.+)$/.exec(trimmed);
    const numMatch = /^\d+[.)]\s+(.+)$/.exec(trimmed);

    if (!trimmed) {
      flushPara(`p-${idx}`);
      flushList(`l-${idx}`);
      return;
    }

    if (bulletMatch) {
      flushPara(`p-${idx}`);
      if (listType === "ol") flushList(`l-${idx}`);
      listType = "ul";
      listItems.push(bulletMatch[1]);
      return;
    }

    if (numMatch) {
      flushPara(`p-${idx}`);
      if (listType === "ul") flushList(`l-${idx}`);
      listType = "ol";
      listItems.push(numMatch[1]);
      return;
    }

    flushList(`l-${idx}`);
    paraLines.push(trimmed);
  });

  flushPara("p-end");
  flushList("l-end");

  return <div className="space-y-2">{blocks}</div>;
}
