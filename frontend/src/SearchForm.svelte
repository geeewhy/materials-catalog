<script>
  import { untrack } from 'svelte';

  let { catalog, params, onfilter } = $props();
  let description = $state(untrack(() => params.get('q') ?? ''));
  let categoryId = $state(untrack(() => params.get('category') ?? ''));
  let groups = $state(untrack(() => {
    const selected = params.getAll('tag_group').map(group => group.split(','));
    return selected.length ? selected : [[]];
  }));

  function categoryPath(category) {
    const names = [category.name];
    while (category.parent_id) {
      category = catalog.categories.find(item => item.id === category.parent_id);
      names.unshift(category.name);
    }
    return names.join(' / ');
  }

  $effect(() => {
    const query = new URLSearchParams();
    if (description.trim()) query.set('q', description.trim());
    if (categoryId) query.set('category', categoryId);
    for (const group of groups) {
      if (group.length) query.append('tag_group', group.join(','));
    }
    untrack(() => onfilter(query));
  });

  function clear() {
    description = '';
    categoryId = '';
    groups = [[]];
  }
</script>

<form onsubmit={event => event.preventDefault()}>
  <label>Description <input name="q" type="search" bind:value={description} /></label>
  <label>Category
    <select name="category" bind:value={categoryId}>
      <option value="">All categories</option>
      {#each catalog.categories as category}
        <option value={String(category.id)}>{categoryPath(category)}</option>
      {/each}
    </select>
  </label>
  {#each groups as _, index}
    <fieldset>
      <legend>{index ? 'Or match all of these tags' : 'Match all selected tags'}</legend>
      {#each catalog.tags as tag}
        <label><input type="checkbox" bind:group={groups[index]} value={String(tag.id)} />{tag.name}</label>
      {/each}
      {#if index > 0}
        <button type="button" onclick={() => groups.splice(index, 1)}>Remove alternative</button>
      {/if}
    </fieldset>
  {/each}
  <button type="button" onclick={() => groups.push([])}>Add alternative</button>
  <button type="button" onclick={clear}>Clear</button>
</form>

<style>
  fieldset { margin: .75rem 0; border: 1px solid #bbb; }
  label { display: inline-block; margin-right: .75rem; }
</style>
