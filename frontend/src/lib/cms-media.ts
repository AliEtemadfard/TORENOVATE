export function createCmsMediaResolver(apiBase?: string, publicApiBase?: string) {
  const internal = apiBase && URL.canParse(apiBase) ? new URL(apiBase) : undefined;
  const browser = publicApiBase && URL.canParse(publicApiBase) ? new URL(publicApiBase) : undefined;
  const internalPath = internal && `${internal.pathname.replace(/\/$/, "")}/media/`;

  return function resolveCmsMediaUrl(value: string): string {
    if (!internal || !internalPath || !browser || !URL.canParse(value)) return value;
    const source = new URL(value);
    if (source.origin !== internal.origin || !source.pathname.startsWith(internalPath)) return value;

    const target = new URL(browser);
    target.pathname = `${browser.pathname.replace(/\/$/, "")}/media/${source.pathname.slice(internalPath.length)}`;
    target.search = source.search;
    target.hash = source.hash;
    return target.href;
  };
}
