(function () {
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const coarsePointer = window.matchMedia('(pointer: coarse)').matches;

    // 1. Mobile Sidebar Drawer + Backdrop + Escape key
    const sidebar = document.getElementById('appSidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    const toggleBtn = document.getElementById('menuToggleBtn');

    function setSidebarOpen(isOpen) {
        if (!sidebar) return;
        sidebar.classList.toggle('open', isOpen);
        if (backdrop) backdrop.classList.toggle('visible', isOpen);
        if (toggleBtn) toggleBtn.setAttribute('aria-expanded', String(isOpen));
    }

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            setSidebarOpen(!sidebar.classList.contains('open'));
        });
    }
    if (backdrop) {
        backdrop.addEventListener('click', () => setSidebarOpen(false));
    }
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && sidebar && sidebar.classList.contains('open')) {
            setSidebarOpen(false);
        }
        // '/' shortcut to focus page search input
        if (
            e.key === '/' &&
            document.activeElement &&
            !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)
        ) {
            const searchInput = document.querySelector('[data-shortcut-search]');
            if (searchInput) {
                e.preventDefault();
                searchInput.focus();
            }
        }
    });

    // 2. Spotlight Hover Tracking on KPI Cards (Desktop + Motion Allowed Only)
    if (!reducedMotion && !coarsePointer) {
        document.querySelectorAll('.kpi-card').forEach((card) => {
            card.addEventListener('pointermove', (e) => {
                const rect = card.getBoundingClientRect();
                card.style.setProperty('--spot-x', `${e.clientX - rect.left}px`);
                card.style.setProperty('--spot-y', `${e.clientY - rect.top}px`);
            });
        });
    }

    // 3. Smooth Tabular KPI Counter Roll-Up (rAF decel)
    if (!reducedMotion) {
        document.querySelectorAll('[data-countup]').forEach((el) => {
            const target = parseInt(el.getAttribute('data-countup'), 10);
            if (isNaN(target) || target <= 0) return;
            const duration = 680;
            const startTime = performance.now();

            function tick(now) {
                const elapsed = now - startTime;
                const progress = Math.min(elapsed / duration, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                el.textContent = String(Math.round(target * eased));
                if (progress < 1) {
                    requestAnimationFrame(tick);
                } else {
                    el.textContent = String(target);
                }
            }
            requestAnimationFrame(tick);
        });
    }

    // 4. Interactive Patient Overview Chart Tooltip
    const chartTooltip = document.getElementById('chartTooltip');
    const barGroups = document.querySelectorAll('.chart-bar-group');
    if (chartTooltip && barGroups.length) {
        barGroups.forEach((group) => {
            const month = group.getAttribute('data-month');
            const count = group.getAttribute('data-count');
            const showTip = () => {
                chartTooltip.textContent = `${month}: ${count} patient${count === '1' ? '' : 's'}`;
                chartTooltip.classList.add('visible');
            };
            const hideTip = () => {
                chartTooltip.classList.remove('visible');
            };
            group.addEventListener('mouseenter', showTip);
            group.addEventListener('focus', showTip);
            group.addEventListener('mouseleave', hideTip);
            group.addEventListener('blur', hideTip);
        });
    }

    // 5. Tactile Form Submit Loading State
    document.querySelectorAll('form[data-loading-submit]').forEach((form) => {
        form.addEventListener('submit', () => {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (!submitBtn || submitBtn.classList.contains('is-loading')) return;
            submitBtn.classList.add('is-loading');
            const label = submitBtn.getAttribute('data-loading-text') || 'Processing...';
            submitBtn.innerHTML = `<span class="btn-spinner" aria-hidden="true"></span><span>${label}</span>`;
        });
    });

    // 6. Dismissible Toast Alerts
    document.querySelectorAll('.alert-close').forEach((btn) => {
        btn.addEventListener('click', () => {
            const alert = btn.closest('.alert');
            if (alert) alert.remove();
        });
    });
})();
