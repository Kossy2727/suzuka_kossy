const labels = ['中学一年','中学二年','中学三年','高校一年','高校二年','高校三年'];
const chooser = document.querySelector('.chooser');
const list = document.querySelector('#year-list');
labels.forEach((label,index) => {
  const year = 2021 + index;
  const range = year + '.04 — ' + (year + 1) + '.03';
  if (chooser) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = year;
    button.setAttribute('aria-label', year+'年度 '+label);
    button.setAttribute('aria-pressed', String(index === 0));
    button.addEventListener('click', () => {
      chooser.querySelectorAll('button').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
      document.querySelector('#year').textContent = year;
      document.querySelector('#grade').textContent = label + '　·　' + range;
    });
    chooser.append(button);
  }
  if (list) {
    const row = document.createElement('li');
    for (const [element, value] of [['strong',year],['span',label],['small',range]]) {
      const cell = document.createElement(element);
      cell.textContent = value;
      row.append(cell);
    }
    list.append(row);
  }
});
