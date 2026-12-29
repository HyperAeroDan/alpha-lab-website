// Filters the publication list. Without JavaScript the full list still shows.
{
  const $ = id => document.getElementById(id), q = $('q'), area = $('area'), type = $('type');
  const items = [...document.querySelectorAll('.year li')], years = [...document.querySelectorAll('.year')];
  const text = new Map(items.map(li => [li, li.textContent.toLowerCase()]));
  const run = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    for (const li of items) {
      const t = li.dataset.t, other = t !== 'journal' && t !== 'conference';
      const ok = words.every(w => text.get(li).includes(w)) && (!area.value || li.dataset.a.split(' ').includes(area.value))
        && (!type.value || (type.value === 'other' ? other : t === type.value));
      li.hidden = !ok; n += ok;
    }
    for (const y of years) y.hidden = !y.querySelector('li:not([hidden])');
    $('count').textContent = n ? `Showing ${n} of ${items.length}` : 'Nothing matches. Try fewer words.';
  };
  $('filter').hidden = false;
  $('filter').addEventListener('input', run);
  $('filter').addEventListener('submit', ev => ev.preventDefault());
  run();
}
