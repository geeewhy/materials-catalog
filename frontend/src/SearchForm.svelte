<script>
  import { filterOptions } from './catalog.js';
  import { untrack } from 'svelte';

  let { catalog, params, onfilter } = $props();
  let description = $state(untrack(() => params.get('q') ?? ''));
  let categoryId = $state(untrack(() => params.get('category') ?? ''));
  let tags = $state(untrack(() => catalog.tags));
  let loadedCategory = $state(untrack(() => categoryId));
  let tagError = $state('');

  function availableGroups(groups, options) {
    const ids = new Set(options.map(tag => String(tag.id)));
    const kept = groups.map(group => group.filter(id => ids.has(id))).filter(group => group.length);
    return kept.length ? kept : [[]];
  }

  let groups = $state(untrack(() => {
    const selected = params.getAll('tag_group').map(group => group.split(','));
    return availableGroups(selected, tags);
  }));

  $effect(() => {
    const category = categoryId;
    tagError = '';
    if (category === loadedCategory) return;
    const request = new AbortController();
    filterOptions(category, request.signal).then(options => {
      if (request.signal.aborted) return;
      tags = options.tags;
      groups = availableGroups(groups, tags);
      loadedCategory = category;
    }).catch(error => {
      if (!request.signal.aborted) tagError = error.message;
    });
    return () => request.abort();
  });

  function categoryPath(category) {
    const names = [category.name];
    while (category.parent_id) {
      category = catalog.categories.find(item => item.id === category.parent_id);
      names.unshift(category.name);
    }
    return names.join(' / ');
  }

  $effect(() => {
    if (categoryId !== loadedCategory) return;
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
  {#if tagError}
    <p role="alert">{tagError}</p>
  {:else if categoryId !== loadedCategory}
    <p role="status">Loading tags…</p>
  {:else if tags.length}
    {#each groups as _, index}
      <fieldset>
        <legend>{index ? 'Or match all of these tags' : 'Match all selected tags'}</legend>
        {#each tags as tag}
          <label><input type="checkbox" bind:group={groups[index]} value={String(tag.id)} />{tag.name}</label>
        {/each}
        {#if index > 0}
          <button type="button" onclick={() => groups.splice(index, 1)}>Remove alternative</button>
        {/if}
      </fieldset>
    {/each}
    <button type="button" onclick={() => groups.push([])}>Add alternative</button>
  {:else}
    <p>No tags in this category.</p>
  {/if}
  <button type="button" onclick={clear}>Clear</button>
</form>

<style>
  fieldset { margin: .75rem 0; border: 1px solid #bbb; }
  label { display: inline-block; margin-right: .75rem; }
</style>
