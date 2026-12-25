// Keep all manuals accessible when JavaScript is disabled.
const directory = document.querySelector('.pg-home-docs');
const filter = directory.querySelector('.pg-projects__filter');
const input = filter.querySelector('input');
const status = directory.querySelector('[role="status"]');
const intro = status.textContent;
const groups = directory.querySelectorAll('.pg-projects__group');

// Match common spellings such as "pg_exporter" and "PG Exporter".
function normalize(value) {
  return value.normalize('NFKC').toLowerCase().replace(/[\s_-]+/g, '');
}

function filterProjects() {
  const query = normalize(input.value);
  let count = 0;
  for (const group of groups) {
    let matches = 0;
    for (const row of group.querySelectorAll('.pg-project')) {
      row.hidden = !normalize(row.textContent).includes(query);
      if (!row.hidden) matches++;
    }
    group.hidden = matches === 0;
    count += matches;
  }
  status.textContent = !query ? intro : count ? `找到 ${count} 个项目` : '没有匹配的项目。';
}

filter.hidden = false;
input.addEventListener('input', filterProjects);
filterProjects();
