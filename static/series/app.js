(function () {
  'use strict';
  const form = document.querySelector('#serialForm');
  const fields = document.querySelector('#serialFields');
  const message = document.querySelector('#message');
  const results = document.querySelector('#serialResults');
  const inputs = Object.fromEntries(['chassis', 'engine', 'plate', 'paint', 'trim'].map(name => [name, document.querySelector('#' + name + 'Input')]));
  const statuses = {
    documented: 'Code documenté', specialist: 'Référence spécialiste', estimated: 'Estimation / à confirmer',
    transcribed: 'Inscription recopiée', unavailable: 'Non déductible', conflict: 'Contradiction',
  };
  let reference = null;
  let csrfToken = '';

  async function fetchJson(url, options = {}) {
    const headers = {...options.headers};
    if (options.method === 'POST') headers['X-CSRF-Token'] = csrfToken;
    const response = await fetch(url, {...options, headers, credentials: 'same-origin', cache: 'no-store'});
    if (response.status === 401) { window.location.replace('/'); throw new Error('Session expirée.'); }
    if (!response.ok) throw new Error('Chargement impossible (HTTP ' + response.status + '). Réessayez en rechargeant la page.');
    return response.json();
  }

  function node(tag, value, className) {
    const element = document.createElement(tag);
    if (value) element.textContent = value;
    if (className) element.className = className;
    return element;
  }

  function sourceItem(id) {
    const source = reference.sources[id];
    const item = node('li');
    const link = node('a', source.title);
    link.href = source.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    item.append(link, node('span', ' — ' + source.kind + '. ' + source.scope));
    return item;
  }

  function render(payload) {
    const groupContainer = document.querySelector('#resultGroups');
    const warnings = document.querySelector('#serialWarnings');
    const sources = document.querySelector('#usedSources');
    groupContainer.replaceChildren(); warnings.replaceChildren(); sources.replaceChildren();
    if (payload.warnings.length) {
      warnings.append(node('h3', 'Points à vérifier'));
      const list = node('ul');
      for (const warning of payload.warnings) list.append(node('li', warning));
      warnings.append(list);
    }
    warnings.classList.toggle('hidden', !payload.warnings.length);
    for (const group of payload.groups) {
      const section = node('section', '', 'serial-result-group');
      section.append(node('h3', group.title));
      const list = node('dl', '', 'serial-facts');
      for (const field of group.fields) {
        const row = node('div', '', 'serial-fact');
        const value = node('dd');
        value.append(node('span', field.value, 'serial-value'));
        value.append(node('span', statuses[field.status], 'serial-certainty certainty-' + field.status));
        if (field.sources.length) value.append(node('span', 'Sources : ' + field.sources.map(id => reference.sources[id].title).join(' ; '), 'serial-field-source'));
        row.append(node('dt', field.label), value);
        list.append(row);
      }
      section.append(list); groupContainer.append(section);
    }
    for (const id of payload.sources) sources.append(sourceItem(id));
    document.querySelector('#resultSummary').textContent = payload.identified ? 'Lecture terminée — voir la portée de chaque résultat' : 'Aucune identification certaine — complétez ou vérifiez les inscriptions';
    results.classList.remove('hidden');
    results.focus({preventScroll: true});
    results.scrollIntoView({block: 'start', behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
  }

  form.addEventListener('submit', event => {
    event.preventDefault();
    message.classList.add('hidden');
    if (!reference) return;
    const values = Object.fromEntries(Object.entries(inputs).map(([name, element]) => [name, element.value]));
    const payload = window.OpelGTSerials.analyse(values, reference);
    if (payload.errors.length) {
      results.classList.add('hidden');
      message.textContent = payload.errors.join(' ');
      message.classList.remove('hidden');
      inputs.chassis.focus();
      return;
    }
    render(payload);
  });
  function clearResults() {
    results.classList.add('hidden');
    message.classList.add('hidden');
    document.querySelector('#resultGroups').replaceChildren();
    document.querySelector('#serialWarnings').replaceChildren();
    document.querySelector('#usedSources').replaceChildren();
    document.querySelector('#resultSummary').textContent = '';
  }
  form.addEventListener('reset', clearResults);
  // Avoid showing a prior analysis beside inscriptions which have since changed.
  form.addEventListener('input', clearResults);
  window.addEventListener('pagehide', () => { form.reset(); });
  document.querySelector('#logoutButton').addEventListener('click', async () => {
    form.reset();
    window.SessionTimer.stop();
    window.SessionLifecycle.stop();
    window.PortalUI.stopConnectivity();
    try { await fetchJson('/api/logout', {method: 'POST'}); } catch { /* The login page will recheck the session. */ }
    window.location.replace('/');
  });

  async function initialize() {
    const session = await fetchJson('/api/session');
    if (!session.authenticated) { window.location.replace('/'); return; }
    csrfToken = session.csrfToken || '';
    window.SessionTimer.start({expiresAt: session.expiresAt, serverTime: session.serverTime,
      durationMinutes: session.durationMinutes, element: document.querySelector('#sessionRemaining'),
      onExpire: () => { form.reset(); window.SessionLifecycle.expire(); }});
    window.SessionLifecycle.start({sessionKind: 'member', token: csrfToken});
    window.PortalUI.startConnectivity();
    reference = await fetchJson('/static/series/reference.json?v=1.1.45');
    for (const id of Object.keys(reference.sources)) document.querySelector('#allSources').append(sourceItem(id));
    document.querySelector('#referenceScope').textContent = reference.scope + ' Référentiel vérifié le 27 décembre 2026.';
    document.querySelector('#loadingStatus').classList.add('hidden');
    fields.disabled = false;
  }
  initialize().catch(() => {
    document.querySelector('#loadingStatus').classList.add('hidden');
    message.textContent = 'Le référentiel ou la session n’a pas pu être chargé. Rechargez la page pour réessayer.';
    message.classList.remove('hidden');
  });
})();
