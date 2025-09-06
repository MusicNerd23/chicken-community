// Dark mode toggle + persistence
(function () {
  const STORAGE_KEY = 'theme';
  const root = document.documentElement; // <html>

  function applyTheme(theme) {
    if (theme === 'dark') root.classList.add('dark');
    else root.classList.remove('dark');
  }

  // Initial apply: localStorage or system preference
  const stored = localStorage.getItem(STORAGE_KEY);
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  applyTheme(stored || (prefersDark ? 'dark' : 'light'));

  // Toggle handler
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-toggle-theme]');
    if (!btn) return;
    const next = root.classList.contains('dark') ? 'light' : 'dark';
    localStorage.setItem(STORAGE_KEY, next);
    applyTheme(next);
  });
})();

// Simple modal toggling (data-modal-open="#id", [data-modal-close])
(function () {
  function openModal(sel) {
    const el = document.querySelector(sel);
    if (el) el.classList.remove('hidden');
  }
  function closeModal(el) {
    el.classList.add('hidden');
  }
  document.addEventListener('click', (e) => {
    const open = e.target.closest('[data-modal-open]');
    if (open) {
      const sel = open.getAttribute('data-modal-open');
      if (sel) openModal(sel);
      return;
    }
    const close = e.target.closest('[data-modal-close]');
    if (close) {
      const modal = close.closest('.fixed');
      if (modal) closeModal(modal);
      return;
    }
    // click on backdrop closes
    const backdrop = e.target.classList.contains('fixed') && e.target.id && e.target.classList.contains('inset-0') ? e.target : null;
    if (backdrop) closeModal(backdrop);
  });
})();

// Mobile nav toggle
(function () {
  const panel = document.querySelector('[data-nav-panel]');
  document.addEventListener('click', (e) => {
    const t = e.target.closest('[data-nav-toggle]');
    if (t) {
      if (panel) panel.classList.toggle('hidden');
    }
  });
})();

// Profile dropdown toggle
(function () {
  document.addEventListener('click', (e) => {
    const toggle = e.target.closest('[data-profile-toggle]');
    const wrap = e.target.closest('[data-profile]');
    document.querySelectorAll('[data-profile-menu]').forEach((m) => m.classList.add('hidden'));
    if (toggle && wrap) {
      const menu = wrap.querySelector('[data-profile-menu]');
      if (menu) menu.classList.toggle('hidden');
    }
  });
})();

// Reaction picker (show on hover, basic)
(function () {
  document.addEventListener('mouseover', (e) => {
    const trigger = e.target.closest('[data-reaction-trigger]');
    if (!trigger) return;
    const box = trigger.closest('[data-reaction]')?.querySelector('[data-reaction-picker]');
    if (box) box.classList.remove('hidden');
  });
  document.addEventListener('mouseout', (e) => {
    const container = e.target.closest('[data-reaction]');
    if (!container) return;
    const related = e.relatedTarget;
    if (!container.contains(related)) {
      const box = container.querySelector('[data-reaction-picker]');
      if (box) box.classList.add('hidden');
    }
  });
})();
