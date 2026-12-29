<script>
  import { onMount, onDestroy } from 'svelte';
  import { getJSON, filterOptions } from './catalog.js';
  import SearchForm from './SearchForm.svelte';
  import ScrollLoader from './ScrollLoader.svelte';
  import ProductList from './ProductList.svelte';

  const params = new URLSearchParams(window.location.search);
  let catalog = $state(null);
  let result = $state(null);
  let error = $state('');

  let loading = $state(true);
  let previous;
  let timer;
  let request;

  let loadingMore = $state(false);
  let moreError = $state('');

  async function loadMore() {
    if (loading || loadingMore || !result || result.page >= result.pages) return;
    const { signal } = request;
    const query = new URLSearchParams(previous);
    query.set('page', result.page + 1);
    loadingMore = true;
    moreError = '';
    try {
      const next = await getJSON('/api/products/?' + query, signal);
      if (signal.aborted) return;
      const existing = new Set(result.results.map(product => product.id));
      const additions = next.results.filter(product => !existing.has(product.id));
      result = { ...next, results: [...result.results, ...additions] };
    } catch (cause) {
      if (!signal.aborted) moreError = cause.message;
    } finally {
      if (!signal.aborted) loadingMore = false;
    }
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
    loadingMore = false;
    moreError = '';
    result = null;
    error = '';
    const { signal } = request;
    timer = setTimeout(async () => {
      try {
        const page = await getJSON('/api/products/?' + query, signal);
        if (!signal.aborted) result = page;
      } catch (cause) {
        if (!signal.aborted) error = cause.message;
      } finally {
        if (!signal.aborted) loading = false;
      }
    }, typing ? 200 : 0);
  }

  onMount(async () => {
    try {
      catalog = await filterOptions(params.get('category'));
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
    <ProductList products={result.results} total={result.total} />
    {#if result.page < result.pages}
      {#if moreError}
        <p role="alert">{moreError} <button onclick={loadMore}>Retry</button></p>
      {:else if loadingMore}
        <p role="status">Loading more products…</p>
      {:else}
        <ScrollLoader onloadmore={loadMore} />
      {/if}
    {/if}
  {:else}
    <p role="status">Loading catalog…</p>
  {/if}
  <a href="/admin/">Manage catalog</a>
</main>

<style>
  main { max-width: 68rem; margin: 2rem auto; padding: 0 1rem; font: 1rem/1.45 system-ui, sans-serif; }
</style>
