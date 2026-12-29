<script>
  import { onMount, onDestroy } from 'svelte';
  import { getJSON, filterOptions } from './catalog.js';
  import SearchForm from './SearchForm.svelte';
  import ProductList from './ProductList.svelte';

  const params = new URLSearchParams(window.location.search);
  let catalog = $state(null);
  let result = $state(null);
  let error = $state('');

  let loading = $state(true);
  let previous;
  let timer;
  let request;

  function filter(query) {
    if (!previous && params.has('page')) query.set('page', params.get('page'));
    load(query);
  }

  function changePage(number) {
    const query = new URLSearchParams(previous);
    if (number === 1) query.delete('page');
    else query.set('page', number);
    load(query);
  }

  function load(query) {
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
    {#if result.pages > 1}
      <nav aria-label="Result pages">
        <button disabled={result.page === 1} onclick={() => changePage(result.page - 1)}>Previous</button>
        Page {result.page} of {result.pages}
        <button disabled={result.page === result.pages} onclick={() => changePage(result.page + 1)}>Next</button>
      </nav>
    {/if}
  {:else}
    <p role="status">Loading catalog…</p>
  {/if}
  <a href="/admin/">Manage catalog</a>
</main>

<style>
  main { max-width: 68rem; margin: 2rem auto; padding: 0 1rem; font: 1rem/1.45 system-ui, sans-serif; }
</style>
