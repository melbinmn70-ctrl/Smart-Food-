// ── Initialize AOS animations ─────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', function () {
    AOS.init({ duration: 700, once: true, offset: 80 });

    // Auto-dismiss toasts after 4s
    document.querySelectorAll('.toast').forEach(function (t) {
        setTimeout(function () {
            try { new bootstrap.Toast(t).hide(); } catch (e) {}
        }, 4000);
    });

    // Navbar scroll effect: slightly darken on scroll
    window.addEventListener('scroll', function () {
        var nav = document.querySelector('.sf-navbar');
        if (nav) {
            nav.style.background = window.scrollY > 50
                ? 'rgba(10,10,10,0.99)'
                : 'rgba(13,13,13,0.97)';
        }
    });
});

// ── CSRF helper ───────────────────────────────────────────────────────────
function getCsrf() {
    var match = document.cookie.split('; ').find(function (r) { return r.startsWith('csrftoken='); });
    return match ? match.split('=')[1] : '';
}

// ── Add to cart (AJAX) ────────────────────────────────────────────────────
function addToCartAjax(itemId, btn) {
    fetch('/cart/add/' + itemId + '/', {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCsrf() }
    })
    .then(function (r) { return r.json(); })
    .then(function (data) {
        if (data.success) {
            // Update all cart badge elements
            document.querySelectorAll('#cart-badge').forEach(function (b) {
                b.textContent = data.cart_count;
            });
            // Button feedback
            if (btn) {
                var orig = btn.innerHTML;
                btn.innerHTML = '<i class="fas fa-check"></i> Added!';
                btn.style.background = '#198754';
                setTimeout(function () {
                    btn.innerHTML = orig;
                    btn.style.background = '';
                }, 1500);
            }
        }
    })
    .catch(function (e) { console.error('Cart error:', e); });
}

// ── Toggle wishlist (AJAX) ────────────────────────────────────────────────
function toggleWishlist(itemId, btn) {
    fetch('/wishlist/toggle/' + itemId + '/', {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCsrf() }
    })
    .then(function (r) { return r.json(); })
    .then(function (data) {
        if (data.success) {
            if (data.status === 'added') {
                btn.classList.add('active');
                btn.innerHTML = '<i class="fas fa-heart"></i>';
            } else {
                btn.classList.remove('active');
                btn.innerHTML = '<i class="far fa-heart"></i>';
            }
        }
    })
    .catch(function (e) { console.error('Wishlist error:', e); });
}

// ── Cart page: update total display ──────────────────────────────────────
function refreshCartTotals(data) {
    var sub  = document.getElementById('cart-subtotal');
    var gst  = document.getElementById('cart-gst');
    var del  = document.getElementById('cart-delivery');
    var tot  = document.getElementById('cart-total');
    var disc = document.getElementById('cart-discount-val');

    if (sub) sub.textContent = '₹' + parseFloat(data.subtotal).toFixed(2);
    if (gst) gst.textContent = '₹' + parseFloat(data.gst).toFixed(2);
    if (del) del.textContent = data.delivery === 0 ? 'FREE' : '₹' + data.delivery;

    // Include any applied coupon discount in total display
    var appliedDiscount = parseFloat(document.getElementById('applied-discount-amount')?.value || 0);
    var grandTotal = parseFloat(data.total) - appliedDiscount;
    if (tot) tot.textContent = '₹' + grandTotal.toFixed(2);
    if (disc && appliedDiscount > 0) disc.textContent = '- ₹' + appliedDiscount.toFixed(2);
}

// ── Update quantity (AJAX) ────────────────────────────────────────────────
function updateQty(itemId, qty) {
    var form = new FormData();
    form.append('quantity', qty);
    form.append('csrfmiddlewaretoken', getCsrf());

    fetch('/cart/update/' + itemId + '/', {
        method: 'POST',
        body: form,
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(function (r) { return r.json(); })
    .then(function (data) {
        if (data.success) {
            document.querySelectorAll('#cart-badge').forEach(function (b) {
                b.textContent = data.cart_count;
            });
            refreshCartTotals(data);
            if (qty === 0) location.reload();
        }
    })
    .catch(function (e) { console.error('Update qty error:', e); });
}

// ── Change quantity buttons ───────────────────────────────────────────────
var cartQuantities = {};

function changeQty(itemId, current, delta) {
    if (!(itemId in cartQuantities)) cartQuantities[itemId] = current;
    var newQty = cartQuantities[itemId] + delta;
    if (newQty < 0) return;
    cartQuantities[itemId] = newQty;

    var qtyEl = document.getElementById('qty-' + itemId);
    if (qtyEl) qtyEl.textContent = newQty;
    updateQty(itemId, newQty);
}

// ── Remove item from cart ─────────────────────────────────────────────────
function removeItem(itemId) {
    fetch('/cart/remove/' + itemId + '/', {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCsrf() }
    })
    .then(function () { location.reload(); })
    .catch(function (e) { console.error('Remove error:', e); });
}

// ── Apply coupon ──────────────────────────────────────────────────────────
function applyCoupon() {
    var code = document.getElementById('coupon-input').value.trim().toUpperCase();
    if (!code) return;

    var form = new FormData();
    form.append('code', code);
    form.append('csrfmiddlewaretoken', getCsrf());

    fetch('/cart/apply-coupon/', {
        method: 'POST',
        body: form,
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(function (r) { return r.json(); })
    .then(function (data) {
        var msg = document.getElementById('coupon-msg');
        if (msg) {
            msg.textContent = data.message;
            msg.className = data.success
                ? 'mt-2 small fw-600' : 'mt-2 small fw-600';
            msg.style.color = data.success ? '#20c997' : '#f1aeb5';
        }

        if (data.success) {
            var discount = parseFloat(data.discount);

            // Store the discount amount for total recalculation
            var discInput = document.getElementById('applied-discount-amount');
            if (discInput) discInput.value = discount;

            var appliedInput = document.getElementById('applied-coupon');
            if (appliedInput) appliedInput.value = code;

            // Show discount row
            var discRow = document.getElementById('discount-row');
            if (discRow) {
                discRow.style.display = 'flex';
                discRow.classList.add('visible');
            }

            // Update discount display
            var discVal = document.getElementById('discount-val');
            if (discVal) discVal.textContent = '- ₹' + discount.toFixed(2);

            // Recalculate and update grand total
            var totEl = document.getElementById('cart-total');
            if (totEl) {
                var currentTotal = parseFloat(totEl.textContent.replace('₹', '').replace(',', ''));
                var newTotal = currentTotal - discount;
                totEl.textContent = '₹' + newTotal.toFixed(2);
                totEl.style.color = 'var(--orange)';
            }

            // Disable apply button to prevent double-apply
            var applyBtn = document.querySelector('[onclick="applyCoupon()"]');
            if (applyBtn) {
                applyBtn.textContent = '✓ Applied';
                applyBtn.style.background = '#198754';
                applyBtn.disabled = true;
            }
        }
    })
    .catch(function (e) { console.error('Coupon error:', e); });
}
