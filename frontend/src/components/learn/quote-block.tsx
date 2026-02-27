interface QuoteBlockProps {
  text: string;
  textCn?: string;
  author: string;
  source: string;
  year?: number;
}

export function QuoteBlock({ text, textCn, author, source, year }: QuoteBlockProps) {
  return (
    <blockquote className="my-6 border-l-4 border-berkshire-gold bg-berkshire-gold/5 rounded-r-lg p-4">
      <p className="text-base italic font-serif leading-relaxed">
        &ldquo;{textCn || text}&rdquo;
      </p>
      {textCn && text && (
        <p className="text-sm text-muted-foreground mt-2 italic">{text}</p>
      )}
      <footer className="mt-3 text-sm text-muted-foreground">
        — {author === "buffett" ? "沃伦·巴菲特" : author === "munger" ? "查理·芒格" : author}
        {source && `, ${source}`}
        {year && ` (${year})`}
      </footer>
    </blockquote>
  );
}
