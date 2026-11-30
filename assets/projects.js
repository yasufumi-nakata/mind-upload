/* Optional directory filtering; links and project content work without JavaScript. */
(function () {
  var filters = document.querySelector('.project-filters');
  if (!filters) return;
  var buttons = Array.from(filters.querySelectorAll('[data-project-filter]'));
  var groups = ['questions', 'systems', 'practice'].map(function (id) { return document.getElementById(id); });
  var count = document.getElementById('project-count');
  function select(value) {
    var visible = 0;
    groups.forEach(function (group) {
      group.hidden = value !== 'all' && group.id !== value;
      if (!group.hidden) visible += group.querySelectorAll('.project-card').length;
    });
    buttons.forEach(function (button) { button.setAttribute('aria-pressed', String(button.dataset.projectFilter === value)); });
    count.textContent = document.documentElement.lang === 'ja' ? visible + '件のプロジェクト' : visible + ' projects';
  }
  buttons.forEach(function (button) {
    button.addEventListener('click', function () { select(button.dataset.projectFilter); });
  });
  filters.hidden = false;
  select('all');
})();
