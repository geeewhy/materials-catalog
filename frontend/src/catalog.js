export async function getJSON(url, signal) {
  const response = await fetch(url, { signal });
  if (!response.ok) throw new Error('Could not load the catalog. Check your filters and try again.');
  return response.json();
}

export function filterOptions(category, signal) {
  const query = category ? '?' + new URLSearchParams({ category }) : '';
  return getJSON('/api/catalog/filters/' + query, signal);
}
