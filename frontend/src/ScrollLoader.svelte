<script>
  import { onMount } from 'svelte';

  let { onloadmore } = $props();
  let target;

  onMount(() => {
    if (!('IntersectionObserver' in window)) return;
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) onloadmore();
    }, { rootMargin: '0px 0px 160px 0px' });
    observer.observe(target);
    return () => observer.disconnect();
  });
</script>

<button bind:this={target} onclick={onloadmore}>Load more products</button>
