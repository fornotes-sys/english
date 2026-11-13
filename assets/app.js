'use strict';
(() => {
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#main-nav');
  const closeMenu = () => { nav?.classList.remove('is-open'); menu?.setAttribute('aria-expanded', 'false'); };
  menu?.addEventListener('click', () => {
    const expanded = menu.getAttribute('aria-expanded') !== 'true';
    menu.setAttribute('aria-expanded', String(expanded));
    nav.classList.toggle('is-open', expanded);
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
  document.addEventListener('click', e => { if (!e.target.closest('.site-header')) closeMenu(); });
  nav?.addEventListener('click', e => { if (e.target.closest('a')) closeMenu(); });

  const catalog = document.querySelector('#catalog-grid');
  if (catalog) {
    const search = document.querySelector('#course-search');
    const filters = [...document.querySelectorAll('[data-filter]')];
    const cards = [...catalog.querySelectorAll('.course-card')];
    let category = 'Все';
    const normalize = text => text.toLocaleLowerCase('ru').replaceAll('ё', 'е').trim();
    function update() {
      let visible = 0;
      const query = normalize(search.value);
      cards.forEach(card => {
        const match = (category === 'Все' || card.dataset.category === category) && normalize(card.dataset.search).includes(query);
        card.hidden = !match;
        if (match) visible++;
      });
      filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
      document.querySelector('#catalog-count').textContent = `Найдено: ${visible} из ${cards.length}`;
      catalog.querySelector('.empty').hidden = visible !== 0;
    }
    filters.forEach(button => button.addEventListener('click', () => { category = button.dataset.filter; update(); }));
    search.addEventListener('input', update);
    update();
  }

  document.querySelectorAll('[data-video]').forEach(button => {
    button.addEventListener('click', () => {
      const url = new URL(button.dataset.video);
      if (!['player.vimeo.com', 'www.youtube-nocookie.com'].includes(url.hostname)) return;
      const frame = document.createElement('iframe');
      frame.src = url.href;
      frame.title = 'Видео школы Лены Китовой';
      frame.allow = 'fullscreen; picture-in-picture';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      button.replaceWith(frame);
    });
  });

  const form = document.querySelector('#contact-form');
  if (form) {
    const requested = new URLSearchParams(location.search).get('subject');
    const select = form.elements.subject;
    if ([...select.options].some(option => option.value === requested)) select.value = requested;
    form.addEventListener('submit', e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      const data = new FormData(form);
      const subject = select.options[select.selectedIndex].text;
      const body = `Здравствуйте, Лена!\n\nИмя: ${data.get('name')}\nСвязь: ${data.get('contact')}\nТема: ${subject}\n\n${data.get('message')}`;
      const mailto = `mailto:lovemyenglish@yandex.ru?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      location.href = mailto;
      document.querySelector('#form-status').textContent = 'Письмо подготовлено. Отправьте его в почтовой программе. Если она не открылась, напишите на lovemyenglish@yandex.ru или в Telegram.';
    });
  }

  const dataNode = document.querySelector('#quiz-data');
  if (dataNode) {
    const questions = JSON.parse(dataNode.textContent);
    const start = document.querySelector('#quiz-start');
    const work = document.querySelector('#quiz-work');
    const result = document.querySelector('#quiz-result');
    let current = 0;
    let answers = new Array(questions.length).fill(null);
    const escape = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    function renderQuestion() {
      const question = questions[current];
      work.innerHTML = `<div class="quiz-status" aria-live="polite">Вопрос ${current + 1} из ${questions.length}</div><div class="quiz-progress" role="progressbar" aria-valuemin="0" aria-valuemax="${questions.length}" aria-valuenow="${current}" aria-label="Пройдено вопросов"><span style="width:${current / questions.length * 100}%"></span></div><fieldset><legend tabindex="-1">${escape(question.q)}</legend>${question.options.map((option, i) => `<label class="quiz-option"><input type="radio" name="answer" value="${i}" ${answers[current] === i ? 'checked' : ''}><span>${escape(option)}</span></label>`).join('')}</fieldset><div class="quiz-controls"><button class="btn btn-outline" type="button" id="quiz-prev" ${current === 0 ? 'disabled' : ''}>← Назад</button><button class="btn btn-gold" type="button" id="quiz-next" ${answers[current] === null ? 'disabled' : ''}>${current === questions.length - 1 ? 'Узнать результат' : 'Следующий вопрос →'}</button></div>`;
      work.querySelectorAll('input').forEach(input => input.addEventListener('change', () => {
        answers[current] = Number(input.value);
        work.querySelector('#quiz-next').disabled = false;
      }));
      work.querySelector('#quiz-prev').addEventListener('click', () => { if (current > 0) {current--; renderQuestion();} });
      work.querySelector('#quiz-next').addEventListener('click', () => {
        if (answers[current] === null) return;
        if (current < questions.length - 1) {current++; renderQuestion();} else finish();
      });
      work.querySelector('legend').focus({preventScroll:true});
    }
    function begin() {
      current = 0; answers = new Array(questions.length).fill(null);
      start.hidden = true; result.hidden = true; work.hidden = false;
      renderQuestion();
    }
    function finish() {
      const score = answers.reduce((sum, value, i) => sum + Number(value === questions[i].answer), 0);
      work.hidden = true; result.hidden = false;
      const wrong = questions.map((q, i) => ({...q, selected:answers[i], number:i+1})).filter(q => q.selected !== q.answer);
      result.innerHTML = `<p class="eyebrow">ВАШ РЕЗУЛЬТАТ</p><h2 tabindex="-1">Тест пройден</h2><div class="result-score">${score} / ${questions.length}</div><p>Это проверка знакомой грамматики, а не полная оценка разговорного уровня. Напишите Лене ваш результат — вместе вы подберёте подходящую часть курса.</p><div class="actions"><a class="btn btn-gold" href="https://t.me/JustDoitLena">Обсудить результат ↗</a><button class="btn btn-outline" id="quiz-restart" type="button">Пройти ещё раз</button></div>${wrong.length ? `<details style="margin-top:30px"><summary>Разобрать ошибки (${wrong.length})</summary>${wrong.map(q => `<div class="content-section"><p><strong>${q.number}. ${escape(q.q)}</strong></p><p>Ваш ответ: ${escape(q.options[q.selected])}<br>Правильный ответ: <strong>${escape(q.options[q.answer])}</strong></p></div>`).join('')}</details>` : '<p>Все ответы верные. Отличная работа!</p>'}`;
      result.querySelector('#quiz-restart').addEventListener('click', begin);
      result.querySelector('h2').focus({preventScroll:true});
    }
    document.querySelector('#quiz-begin').addEventListener('click', begin);
  }
  // Keep bookmarks to the old homepage popups useful after migration.
  if (['/', '/index.html'].includes(location.pathname) || location.pathname.endsWith('/index.html')) {
    const oldRoutes = {'#popup:consultations':'consultations.html','#popup:skype':'individual.html','#popup:sales':'sales.html','#popup:form':'courses.html','#zeropopup':'courses.html'};
    if (oldRoutes[location.hash]) location.replace(oldRoutes[location.hash]);
  }
})();
