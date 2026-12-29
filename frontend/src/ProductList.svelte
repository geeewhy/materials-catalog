<script>
  let { products, total } = $props();
</script>

<p role="status">{total} {total === 1 ? 'product' : 'products'}</p>
{#if products.length}
  <ul>
    {#each products as product (product.id)}
      <li>
        <strong>{product.name}</strong> · {product.category.name} · {product.stock} in stock
        <div>{product.description}</div>
        {#if product.tags.length}
          <small>{product.tags.map(tag => tag.name).join(', ')}</small>
        {/if}
      </li>
    {/each}
  </ul>
{/if}

<style>
  li { margin-bottom: .75rem; }
</style>
