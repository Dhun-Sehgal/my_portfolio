/** Normally returns the address unchanged. The offline preview file supplies embedded copies. */
export const asset = (url) => globalThis.__ASSETS__?.[url] ?? url;
