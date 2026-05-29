document.addEventListener('DOMContentLoaded', function () {

    // ---- COUNTER ANIMATION ----
    function animateCounters() {
        const counters = document.querySelectorAll('.stat-number[data-target]');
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
                if (progress < 1) {
                    requestAnimationFrame(update);
                }
            }
            requestAnimationFrame(update);
        });
    }

    // ---- SCROLL TRIGGER FOR COUNTERS ----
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
            card.style.transform =
                'translateY(-6px) perspective(800px) rotateX(' + rotateX + 'deg) rotateY(' + rotateY + 'deg)';
        });

        card.addEventListener('mouseleave', function () {
            card.style.transform = '';
        });
    });

    // ---- ADD PROPERTY FORM VALIDATION ----
    var form = document.querySelector('form');
    if (form && form.action && form.action.indexOf('/add') !== -1) {
        form.addEventListener('submit', function (e) {
            var price = document.getElementById('price');
            var bedrooms = document.getElementById('bedrooms');
            var bathrooms = document.getElementById('bathrooms');
            var area = document.getElementById('area');

            if (price && parseFloat(price.value) < 0) {
                alert('Price cannot be negative.');
                e.preventDefault();
                return;
            }
            if (bedrooms && parseInt(bedrooms.value) < 0) {
                alert('Bedrooms cannot be negative.');
                e.preventDefault();
                return;
            }
            if (bathrooms && parseInt(bathrooms.value) < 0) {
                alert('Bathrooms cannot be negative.');
                e.preventDefault();
                return;
            }
            if (area && parseFloat(area.value) <= 0) {
                alert('Area must be greater than zero.');
                e.preventDefault();
                return;
            }
        });

        // Real-time price formatting
        var priceInput = document.getElementById('price');
        if (priceInput) {
            priceInput.addEventListener('blur', function () {
                var val = parseFloat(this.value);
                if (!isNaN(val) && val > 0) {
                    this.value = val.toFixed(2);
                }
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

    // ---- SMOOTH SCROLL FOR NAV LINKS ----
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (e) {
            var target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

});
