let cart = {};

function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('show');
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function addToCart(id, name, price) {
    if (cart[id]) {
        cart[id].quantity += 1;
    } else {
        cart[id] = { name, price, quantity: 1 };
    }
    updateCartUI();
    showToast(`${name} sepete eklendi`);
}

function updateQuantity(id, change) {
    if (cart[id]) {
        cart[id].quantity += change;
        if (cart[id].quantity <= 0) {
            delete cart[id];
        }
        updateCartUI();
    }
}

function toggleCart() {
    document.getElementById('cart-sheet').classList.toggle('show');
    document.getElementById('cart-overlay').classList.toggle('show');
}

function updateCartUI() {
    const cartItemsContainer = document.getElementById('cart-items');
    const cartCount = document.getElementById('cart-count');
    const cartTotalPrice = document.getElementById('cart-total-price');
    const floatingBar = document.getElementById('floating-checkout');
    const checkoutCount = document.getElementById('checkout-count');
    const checkoutTotal = document.getElementById('checkout-total');
    
    // Reset all menu item quantities first
    document.querySelectorAll('.item-qty').forEach(el => {
        el.textContent = '0';
        el.style.display = 'none';
    });
    document.querySelectorAll('.qty-control-btn.minus').forEach(el => {
        el.style.display = 'none';
    });

    let totalItems = 0;
    let totalPrice = 0;
    let html = '';

    for (const [id, item] of Object.entries(cart)) {
        totalItems += item.quantity;
        totalPrice += item.price * item.quantity;
        
        // Update specific menu item quantity if it exists on current view
        const qtyEl = document.getElementById(`qty-${id}`);
        const minusBtn = document.getElementById(`minus-${id}`);
        if(qtyEl) {
            qtyEl.textContent = item.quantity;
            qtyEl.style.display = 'inline-block';
            if(minusBtn) minusBtn.style.display = 'inline-block';
        }

        html += `
            <div class="cart-item">
                <div class="cart-item-info">
                    <h4>${item.name}</h4>
                    <p>${(item.price * item.quantity).toLocaleString('tr-TR')} TL</p>
                </div>
                <div class="cart-item-actions">
                    <button class="qty-btn" onclick="updateQuantity('${id}', 1)"><i class="fa-solid fa-plus"></i></button>
                    <span class="qty-val">${item.quantity}</span>
                    <button class="qty-btn" onclick="updateQuantity('${id}', -1)"><i class="fa-solid fa-minus"></i></button>
                </div>
            </div>
        `;
    }

    if (totalItems === 0) {
        html = '<div class="empty-cart-msg">Sepetiniz boş.</div>';
        if(floatingBar) floatingBar.style.display = 'none';
    } else {
        if(floatingBar) {
            floatingBar.style.display = 'block';
            checkoutCount.textContent = totalItems;
            checkoutTotal.textContent = totalPrice.toLocaleString('tr-TR') + ' TL';
        }
    }

    cartItemsContainer.innerHTML = html;
    cartCount.textContent = totalItems;
    cartTotalPrice.textContent = totalPrice.toLocaleString('tr-TR') + ' TL';
}

function submitOrder() {
    if (Object.keys(cart).length === 0) {
        showToast('Sepetiniz boş!');
        return;
    }

    const items = Object.entries(cart).map(([id, item]) => ({
        id: id,
        quantity: item.quantity
    }));

    fetch('/api/order/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            table_id: tableId,
            items: items
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showToast('Siparişiniz başarıyla alındı!');
            
            // Save active order ID to track for payment
            localStorage.setItem('active_order_id', data.order_id);
            
            cart = {};
            updateCartUI();
            toggleCart();
            
            // Show pay button after short delay
            setTimeout(() => {
                showActiveOrderButton(data.order_id);
            }, 1000);
        } else {
            showToast(data.error || 'Sipariş verilirken bir hata oluştu');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Ağ hatası. Lütfen tekrar deneyin.');
    });
}

function showActiveOrderButton(orderId) {
    let activeBtn = document.getElementById('active-order-btn');
    if (!activeBtn) {
        activeBtn = document.createElement('div');
        activeBtn.id = 'active-order-btn';
        activeBtn.className = 'active-order-btn glass';
        activeBtn.innerHTML = `
            <div onclick="window.location.href='/checkout/${orderId}/'">
                <i class="fa-solid fa-receipt"></i> Hesabı Öde
            </div>
        `;
        document.querySelector('.app-container').appendChild(activeBtn);
    }
}

// Check for active order on page load
window.addEventListener('DOMContentLoaded', () => {
    const activeOrderId = localStorage.getItem('active_order_id');
    if (activeOrderId) {
        showActiveOrderButton(activeOrderId);
    }
});
