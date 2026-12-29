<script>
  import { onMount } from 'svelte';
  import SearchForm from './SearchForm.svelte';
  import ProductList from './ProductList.svelte';

  const params = new URLSearchParams(window.location.search);
  let catalog = $state(null);
  let products = $state([]);
  let error = $state('');

  async function getJSON(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error('Could not load the catalog. Check your filters and try again.');
    return response.json();
  }

  onMount(async () => {
    try {
      const [options, page] = await Promise.all([
        getJSON('/api/catalog/filters/'),
        getJSON('/api/products/?' + params)
      ]);
      catalog = options;
      products = page.results;
    } catch (cause) {
      error = cause.message;
    }
  });
</script>

<main>
  <h1>Product catalog</h1>
  {#if error}
    <p role="alert">{error} <a href="/">Reset</a></p>
  {:else if catalog}
    <SearchForm {catalog} {params} />
    <ProductList {products} />
  {:else}
    <p role="status">Loading catalog…</p>
  {/if}
  <a href="/admin/">Manage catalog</a>
</main>

<style>
  main { max-width: 68rem; margin: 2rem auto; padding: 0 1rem; font: 1rem/1.45 system-ui, sans-serif; }
</style>
