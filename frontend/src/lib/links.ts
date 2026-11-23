// CMS links are validated on write; also guard older stored content on display.
export function safeContentLink(value?: string, internal = false): string | undefined {
  if (!value || /[\s\\\u0000-\u001f]/u.test(value)) return undefined;
  if (internal && value.startsWith("/") && !value.startsWith("//")) return value;
  try {
    const url = new URL(value);
    if (["https:", "http:"].includes(url.protocol) && !url.username && !url.password) return value;
  } catch { /* Invalid legacy links are hidden. */ }
  return undefined;
}
