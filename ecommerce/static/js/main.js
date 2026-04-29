/* ── Main JS — Vestiya Couture ─────────────────────────────── */

// CSRF token helper
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
           document.cookie.split('; ').find(r => r.startsWith('csrftoken='))?.split('=')[1] || '';
}

// Toast notification
function showToast(message, type = 'success') {
    const id = `toast_${Date.now()}`;
    const bgClass = type === 'success' ? 'bg-success' :
                    type === 'danger' ? 'bg-danger' :
                    type === 'warning' ? 'bg-warning text-dark' : 'bg-info';
    const html = `
        <div id="${id}" class="toast align-items-center text-white ${bgClass} border-0 show mb-2" role="alert" data-bs-autohide="true" data-bs-delay="3500">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>`;
    document.getElementById('dynamicToastArea').insertAdjacentHTML('beforeend', html);
    const el = document.getElementById(id);
    new bootstrap.Toast(el).show();
    el.addEventListener('hidden.bs.toast', () => el.remove());
}

// Initialize existing Django messages as Bootstrap Toasts
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.toast').forEach(el => {
        new bootstrap.Toast(el).show();
    });

    // Sticky navbar shadow on scroll
    window.addEventListener('scroll', () => {
        const nav = document.getElementById('mainNav');
        if (nav) nav.classList.toggle('scrolled', window.scrollY > 20);
    });

    // Wishlist toggle (product list + detail pages)
    document.addEventListener('click', e => {
        const btn = e.target.closest('.wishlist-toggle');
        if (!btn) return;
        e.preventDefault();
        const url = btn.dataset.url;
        const icon = btn.querySelector('i');
        fetch(url, {
            method: 'POST',
            headers: {'X-CSRFToken': getCsrfToken()}
        })
        .then(r => r.json())
        .then(data => {
            if (data.in_wishlist) {
                btn.classList.add('active');
                if (icon) icon.className = 'fas fa-heart';
            } else {
                btn.classList.remove('active');
                if (icon) icon.className = 'far fa-heart';
            }
            showToast(data.message, 'success');
        })
        .catch(() => showToast('Please login to use wishlist', 'warning'));
    });
});
