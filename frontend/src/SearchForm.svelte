<script>
  import { untrack } from 'svelte';

  let { catalog, params } = $props();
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

  function apply(event) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const query = new URLSearchParams();
    for (const key of ['q', 'category']) {
      const value = data.get(key).trim();
      if (value) query.set(key, value);
    }
    for (const group of groups) {
      if (group.length) query.append('tag_group', group.join(','));
    }
    window.location.search = query.toString();
  }
</script>

<form onsubmit={apply}>
  <label>Description <input name="q" type="search" value={params.get('q') ?? ''} /></label>
  <label>Category
    <select name="category">
      <option value="">All categories</option>
      {#each catalog.categories as category}
        <option value={category.id} selected={String(category.id) === params.get('category')}>{categoryPath(category)}</option>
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
  <button type="submit">Search</button>
  <a href="/">Clear</a>
</form>

<style>
  fieldset { margin: .75rem 0; border: 1px solid #bbb; }
  label { display: inline-block; margin-right: .75rem; }
</style>
