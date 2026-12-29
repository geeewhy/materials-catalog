<script>
  import { onMount, onDestroy } from 'svelte';
  import SearchForm from './SearchForm.svelte';
  import ProductList from './ProductList.svelte';

  const params = new URLSearchParams(window.location.search);
  let catalog = $state(null);
  let products = $state([]);
  let error = $state('');

  let loading = $state(true);
  let previous;
  let timer;
  let request;

  async function getJSON(url, signal) {
    const response = await fetch(url, { signal });
    if (!response.ok) throw new Error('Could not load the catalog. Check your filters and try again.');
    return response.json();
  }

  function filter(query) {
    if (previous?.toString() === query.toString()) return;
    const typing = previous && query.get('q') !== previous.get('q') &&
      query.get('category') === previous.get('category') &&
      query.getAll('tag_group').join(';') === previous.getAll('tag_group').join(';');
    previous = query;
    const url = new URL(window.location.href);
    url.search = query.toString();
    history.replaceState(history.state, '', url);
    clearTimeout(timer);
    request?.abort();
    request = new AbortController();
    loading = true;
    error = '';
    const { signal } = request;
    timer = setTimeout(async () => {
      try {
        const page = await getJSON('/api/products/?' + query, signal);
        if (!signal.aborted) products = page.results;
      } catch (cause) {
        if (!signal.aborted) error = cause.message;
      } finally {
        if (!signal.aborted) loading = false;
      }
    }, typing ? 200 : 0);
  }

  onMount(async () => {
    try {
      catalog = await getJSON('/api/catalog/filters/');
    } catch (cause) {
      error = cause.message;
    }
  });

  onDestroy(() => {
    clearTimeout(timer);
    request?.abort();
  });
</script>

<main>
  <h1>Product catalog</h1>
  {#if catalog}
    <SearchForm {catalog} {params} onfilter={filter} />
  {/if}
  {#if error}
    <p role="alert">{error} <a href="/">Reset</a></p>
  {:else if !loading}
    <ProductList {products} />
  {:else}
    <p role="status">Loading catalog…</p>
  {/if}
  <a href="/admin/">Manage catalog</a>
</main>

<style>
  main { max-width: 68rem; margin: 2rem auto; padding: 0 1rem; font: 1rem/1.45 system-ui, sans-serif; }
</style>
