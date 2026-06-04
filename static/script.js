document.addEventListener('DOMContentLoaded', function () {

    // ---- TOAST SYSTEM ----
    var toast = document.createElement('div');
    toast.id = 'toast';
    toast.style.cssText = 'position:fixed;top:20px;left:50%;transform:translateX(-50%);z-index:9999;display:flex;align-items:center;gap:10px;padding:14px 24px;border-radius:10px;font-weight:600;font-size:0.95rem;box-shadow:0 8px 32px rgba(0,0,0,0.18);transition:all 0.4s cubic-bezier(0.4,0,0.2,1);opacity:0;pointer-events:none;font-family:Segoe UI,system-ui,sans-serif;';
    document.body.appendChild(toast);

    function showToast(message, isAdd) {
        toast.textContent = message;
        toast.style.background = isAdd
            ? 'linear-gradient(135deg,#2ecc71,#27ae60)'
            : 'linear-gradient(135deg,#e74c3c,#c0392b)';
        toast.style.color = '#fff';
        toast.style.opacity = '1';
        toast.style.pointerEvents = 'auto';
        toast.style.transform = 'translateX(-50%) translateY(0)';
        clearTimeout(toast._hide);
        toast._hide = setTimeout(function () {
            toast.style.opacity = '0';
            toast.style.pointerEvents = 'none';
            toast.style.transform = 'translateX(-50%) translateY(-20px)';
        }, 2500);
    }

    // ---- FLASH MESSAGES (from server redirects) ----
    if (window.flashMessages) {
        window.flashMessages.forEach(function (msg) {
            showToast(msg[1], msg[0] === 'success');
        });
    }

    // ---- FAVORITE TOGGLE (AJAX) ----
    var favBadge = document.getElementById('fav-count-badge');
    var favNavLink = document.getElementById('fav-nav-link');

    function updateFavCount(delta) {
        if (!favBadge) return;
        var current = parseInt(favBadge.textContent) || 0;
        var next = current + delta;
        if (next <= 0) {
            favBadge.textContent = '';
        } else {
            favBadge.textContent = next;
        }
        if (favNavLink) {
            favNavLink.style.animation = 'none';
            setTimeout(function () { favNavLink.style.animation = 'favPulse 0.4s ease'; }, 10);
        }
    }

    document.querySelectorAll('.fav-btn').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            var propertyId = btn.getAttribute('data-id');
            var csrfToken = btn.getAttribute('data-csrf') || '';
            var wasFav = btn.innerHTML.indexOf('fill="#e74c3c"') !== -1 || btn.style.color === 'rgb(231, 76, 60)';
            fetch('/api/favorite/' + propertyId, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
                credentials: 'same-origin'
            }).then(function (r) { return r.json(); }).then(function (data) {
                var isFav = data.favorited;
                btn.innerHTML = isFav
                    ? '<svg viewBox="0 0 24 24" width="20" height="20" fill="#e74c3c" stroke="#e74c3c" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>'
                    : '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#999" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>';
                btn.title = isFav ? 'Remove from favorites' : 'Save to favorites';
                btn.style.color = isFav ? '#e74c3c' : '#999';
                updateFavCount(isFav ? 1 : -1);
                showToast(isFav ? 'Added to favorites' : 'Removed from favorites', isFav);
            })['catch'](function () {
                showToast('Please log in to save favorites', false);
            });
        });
    });

    // ---- COUNTER ANIMATION ----
    function animateCounters() {
        var counters = document.querySelectorAll('.stat-number[data-target]');
        counters.forEach(function (el) {
            var target = el.getAttribute('data-target');
            if (isNaN(parseFloat(target))) return;
            var targetNum = parseFloat(target.replace(/,/g, ''));
            if (targetNum === 0) return;
            var duration = 1500;
            var start = performance.now();

            function update(now) {
                var elapsed = now - start;
                var progress = Math.min(elapsed / duration, 1);
                var eased = 1 - Math.pow(1 - progress, 3);
                var current = Math.round(eased * targetNum);
                if (target % 1 !== 0) {
                    el.textContent = (eased * targetNum).toFixed(1);
                } else {
                    el.textContent = current.toLocaleString();
                }
                if (progress < 1) requestAnimationFrame(update);
            }
            requestAnimationFrame(update);
        });
    }

    var statsSection = document.querySelector('.stats');
    var countersAnimated = false;
    function onScroll() {
        if (countersAnimated || !statsSection) return;
        var rect = statsSection.getBoundingClientRect();
        if (rect.top < window.innerHeight - 100) {
            countersAnimated = true;
            animateCounters();
            window.removeEventListener('scroll', onScroll);
        }
    }
    window.addEventListener('scroll', onScroll);
    onScroll();

    // ---- PROPERTY CARD TILT EFFECT ----
    document.querySelectorAll('.property-card').forEach(function (card) {
        card.addEventListener('mousemove', function (e) {
            var rect = card.getBoundingClientRect();
            var x = e.clientX - rect.left;
            var y = e.clientY - rect.top;
            var centerX = rect.width / 2;
            var centerY = rect.height / 2;
            var rotateX = (y - centerY) / 20;
            var rotateY = (centerX - x) / 20;
            card.style.transform = 'translateY(-6px) perspective(800px) rotateX(' + rotateX + 'deg) rotateY(' + rotateY + 'deg)';
        });
        card.addEventListener('mouseleave', function () { card.style.transform = ''; });
    });

    // ---- ADD PROPERTY FORM VALIDATION ----
    var form = document.querySelector('form');
    if (form && form.action && form.action.indexOf('/add') !== -1) {
        form.addEventListener('submit', function (e) {
            var price = document.getElementById('price');
            var bedrooms = document.getElementById('bedrooms');
            var bathrooms = document.getElementById('bathrooms');
            var area = document.getElementById('area');
            if (price && parseFloat(price.value) < 0) { alert('Price cannot be negative.'); e.preventDefault(); return; }
            if (bedrooms && parseInt(bedrooms.value) < 0) { alert('Bedrooms cannot be negative.'); e.preventDefault(); return; }
            if (bathrooms && parseInt(bathrooms.value) < 0) { alert('Bathrooms cannot be negative.'); e.preventDefault(); return; }
            if (area && parseFloat(area.value) <= 0) { alert('Area must be greater than zero.'); e.preventDefault(); return; }
        });
        var priceInput = document.getElementById('price');
        if (priceInput) {
            priceInput.addEventListener('blur', function () {
                var val = parseFloat(this.value);
                if (!isNaN(val) && val > 0) this.value = val.toFixed(2);
            });
        }
    }

    // ---- SEARCH FORM ENHANCEMENT ----
    var searchForm = document.querySelector('.search-bar');
    if (searchForm) {
        searchForm.addEventListener('submit', function (e) {
            var q = this.querySelector('input[name="q"]');
            if (q && q.value.trim() === '' && this.querySelector('select').value === '') {
                e.preventDefault();
                window.location.href = this.action;
            }
        });
    }

    // ---- SMOOTH SCROLL ----
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            var target = document.querySelector(this.getAttribute('href'));
            if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth' }); }
        });
    });

});
