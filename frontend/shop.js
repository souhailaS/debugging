const API_BASE = window.location.origin + '/api';

const urlParams = new URLSearchParams(window.location.search);
const username = urlParams.get('username') || 'guest';

let CURRENT_USER = 'user1';
let USER_DISPLAY_NAME = 'Guest User';

if (username === 'user1') {
    CURRENT_USER = 'user1';
    USER_DISPLAY_NAME = 'User One';
} else if (username) {
    USER_DISPLAY_NAME = username;
}

let cart = [];
let products = {};
let appliedDiscountCode = null;
let pendingOrders = [];

async function loadProducts() {
    const productList = document.getElementById('product-list');
    productList.innerHTML = '<p>Loading products...</p>';

    try {
        const response = await fetch(`${API_BASE}/products`);
        const allProducts = await response.json();

        console.log('Products loaded:', allProducts);

        let html = '<div class="product-grid">';

        allProducts.forEach(product => {
            products[product.id] = product;
            console.log(`Product ${product.id}: discount_percent =`, product.discount_percent);

            const stockStatus = product.stock > 0 ? `${product.stock} units` : 'Out of Stock';
            const btnDisabled = product.stock === 0 ? 'disabled' : '';

            const discountPercent = parseFloat(product.discount_percent || 0);
            const originalPrice = parseFloat(product.price);
            const discountedPrice = originalPrice * (1 - discountPercent / 100);

            let priceHTML = '';
            let discountBadge = '';

            if (discountPercent > 0) {
                discountBadge = `<span class="discount-badge">-${discountPercent.toFixed(0)}%</span>`;
                priceHTML = `
                    <p class="price">
                        <span class="old-price">${originalPrice.toFixed(2)} CHF</span>
                        <span class="new-price">${discountedPrice.toFixed(2)} CHF</span>
                    </p>
                `;
            } else {
                priceHTML = `<p class="price"><strong>${originalPrice.toFixed(2)} CHF</strong></p>`;
            }

            html += `
                <div class="product-card">
                    ${discountBadge}
                    <img src="${API_BASE.replace('/api', '')}${product.image_url}"
                         alt="${product.name}"
                         onerror="this.src='data:image/svg+xml,%3Csvg xmlns=%22http:
                    <h3>${product.name}</h3>
                    ${priceHTML}
                    <p class="stock">In Stock: ${stockStatus}</p>
                    <button onclick="addToCart('${product.id}')" ${btnDisabled}>Add to Cart</button>
                </div>
            `;
        });

        html += '</div>';
        productList.innerHTML = html;
    } catch (error) {
        console.error('Error loading products:', error);
        productList.innerHTML = '<p>Error loading products. Please try again.</p>';
    }
}

async function addToCart(productId) {
    const existing = cart.find(item => item.productId === productId);
    const newQuantity = existing ? existing.quantity + 1 : 1;

    try {
        const response = await fetch(`${API_BASE}/inventory/${productId}/check`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                quantity: newQuantity
            })
        });

        const data = await response.json();

        if (!response.ok || !data.available) {
            alert(`Sorry, only ${data.stock || 0} units available for this product.`);
            return;
        }

        if (existing) {
            existing.quantity++;
        } else {
            cart.push({
                productId: productId,
                quantity: 1
            });
        }

        updateCartDisplay();

    } catch (error) {
        console.error('Error checking stock:', error);
        alert('Failed to check stock availability. Please try again.');
    }
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.productId !== productId);
    updateCartDisplay();
}

async function updateCartDisplay() {
    const cartContent = document.getElementById('cart-content');
    const checkoutBtn = document.getElementById('checkout-btn');
    const discountCodeSection = document.getElementById('discount-code-section');
    const cartHeader = document.getElementById('cart-header');

    if (cart.length === 0) {
        cartContent.innerHTML = '<p>Cart is empty</p>';
        checkoutBtn.style.display = 'none';
        discountCodeSection.style.display = 'none';
        cartHeader.textContent = 'Your Cart';
        return;
    }

    let html = '';
    let subtotal = 0;
    let totalQuantity = 0;
    let productDiscountSavings = 0;

    cart.forEach(item => {
        const product = products[item.productId];
        if (product) {
            const originalPrice = parseFloat(product.price);
            const discountPercent = parseFloat(product.discount_percent || 0);
            const discountedPrice = originalPrice * (1 - discountPercent / 100);

            const itemTotal = discountedPrice * item.quantity;
            subtotal += itemTotal;
            totalQuantity += item.quantity;

            const itemSavings = (originalPrice - discountedPrice) * item.quantity;
            productDiscountSavings += itemSavings;

            let priceDisplay = '';
            if (discountPercent > 0) {
                priceDisplay = `<p>Price: <span style="text-decoration: line-through; color: #666;">${(originalPrice * item.quantity).toFixed(2)}</span> ${itemTotal.toFixed(2)} CHF <span style="color: green; font-size: 11px;">(-${discountPercent}%)</span></p>`;
            } else {
                priceDisplay = `<p>Price: ${itemTotal.toFixed(2)} CHF</p>`;
            }

            html += `
                <div style="border: 1px solid #000; padding: 10px; margin: 5px 0;">
                    <p>${product.name} x ${item.quantity}</p>
                    ${priceDisplay}
                    <button onclick="removeFromCart('${item.productId}')">Remove</button>
                </div>
            `;
        }
    });

    let originalTotal = 0;
    let items = [];
    cart.forEach(item => {
        const product = products[item.productId];
        if (product) {
            const originalPrice = parseFloat(product.price);
            originalTotal += originalPrice * item.quantity;
            for (let i = 0; i < item.quantity; i++) {
                items.push({ price: originalPrice, name: product.name });
            }
        }
    });

    let promoDiscount = 0;
    try {
        const response = await fetch(`${API_BASE}/users/${CURRENT_USER}/discount`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                order_total: originalTotal,
                quantity: totalQuantity,
                items: items
            })
        });
        const data = await response.json();
        promoDiscount = data.discount || 0;
    } catch (error) {
        console.error('Error calculating discount:', error);
    }

    if (productDiscountSavings > 0) {
        html += `<p style="margin-top: 15px; color: green; font-weight: bold;">Product Discounts: -${productDiscountSavings.toFixed(2)} CHF</p>`;
    }

    if (promoDiscount > 0) {
        html += `<p style="color: green; font-weight: bold;">Promo Discount (Buy 2 Get 3rd Free): -${promoDiscount.toFixed(2)} CHF</p>`;
    }

    let finalTotal = subtotal - promoDiscount;
    let totalSavings = productDiscountSavings + promoDiscount;

    let codeDiscountAmount = 0;
    if (appliedDiscountCode) {
        calculateCodeDiscount(finalTotal, appliedDiscountCode.discount_percent).then(codeDiscount => {
            codeDiscountAmount = codeDiscount;
        });
        html += `<p style="color: green; font-weight: bold;">Code ${appliedDiscountCode.code}: -${codeDiscountAmount.toFixed(2)} CHF</p>`;
        finalTotal -= codeDiscountAmount;
        totalSavings += codeDiscountAmount;
    }

    html += `<p style="margin-top: 15px; font-weight: bold;">Subtotal: ${finalTotal.toFixed(2)} CHF</p>`;
    html += `<p style="color: green; font-size: 14px;">You Saved: ${totalSavings.toFixed(2)} CHF</p>`;

    cartHeader.textContent = `Your Cart (${totalQuantity})`;
    cartContent.innerHTML = html;
    checkoutBtn.style.display = 'block';
    discountCodeSection.style.display = 'block';
}

async function calculateCodeDiscount(total, percent) {
    return new Promise((resolve) => {
        setTimeout(() => {
            resolve(total * (percent / 100));
        }, 100);
    });
}

async function applyDiscountCode() {
    const codeInput = document.getElementById('discount-code-input');
    const messageDiv = document.getElementById('discount-code-message');
    const code = codeInput.value.trim();

    if (!code) {
        messageDiv.textContent = 'Please enter a discount code';
        messageDiv.style.color = 'red';
        return;
    }

    try {
        const response = fetch(`${API_BASE}/discount-codes/validate`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                code: code,
                user_id: CURRENT_USER
            })
        });

        const data = await response.json();

        if (response.ok) {
            appliedDiscountCode = data;
            messageDiv.textContent = `${data.description} applied!`;
            messageDiv.style.color = 'green';
            codeInput.value = '';
            updateCartDisplay();
        } else {
            messageDiv.textContent = data.error;
            messageDiv.style.color = 'red';
        }
    } catch (error) {
        messageDiv.textContent = 'Failed to apply discount code';
        messageDiv.style.color = 'red';
    }
}

async function checkout() {
    if (!username || username === 'guest') {
        alert('Please log in as a valid user to place orders!');
        return;
    }

    const checkoutBtn = document.getElementById('checkout-btn');
    checkoutBtn.disabled = true;
    checkoutBtn.textContent = 'Processing...';

    try {
        pendingOrders = [];
        let totalAmount = 0;

        for (const item of cart) {
            const response = await fetch(`${API_BASE}/orders`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    user_id: CURRENT_USER,
                    product_id: item.productId,
                    quantity: item.quantity
                })
            });

            if (response.status !== 201) {
                const error = await response.json();
                alert(`Order failed: ${error.error}`);
                checkoutBtn.disabled = false;
                checkoutBtn.textContent = 'Checkout';
                return;
            }

            const order = await response.json();
            pendingOrders.push(order);
            totalAmount += order.total;
        }

        if (appliedDiscountCode) {
            await fetch(`${API_BASE}/discount-codes/mark-used`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    code: appliedDiscountCode.code,
                    user_id: CURRENT_USER
                })
            });
        }

        showPaymentModal(totalAmount);

    } catch (error) {
        alert(`Checkout failed: ${error.message}`);
        checkoutBtn.disabled = false;
        checkoutBtn.textContent = 'Checkout';
    }
}

function showPaymentModal(totalAmount) {
    const modal = document.getElementById('payment-modal');
    const summary = document.getElementById('payment-order-summary');

    let summaryHTML = `<p><strong>Order Summary</strong></p>`;
    summaryHTML += `<p>Number of Orders: ${pendingOrders.length}</p>`;
    summaryHTML += `<p style="font-size: 18px; font-weight: bold; margin-top: 10px;">Total Amount: ${totalAmount.toFixed(2)} CHF</p>`;

    summary.innerHTML = summaryHTML;
    modal.style.display = 'flex';
}

function closePaymentModal() {
    const modal = document.getElementById('payment-modal');
    modal.style.display = 'none';

    const checkoutBtn = document.getElementById('checkout-btn');
    checkoutBtn.disabled = false;
    checkoutBtn.textContent = 'Checkout';

    document.getElementById('payment-error').style.display = 'none';
    document.getElementById('payment-success').style.display = 'none';
}

async function processPayment() {
    const payBtn = document.getElementById('pay-btn');
    const cancelBtn = document.getElementById('cancel-payment-btn');
    const errorDiv = document.getElementById('payment-error');
    const successDiv = document.getElementById('payment-success');
    const cardNumber = document.getElementById('card-number').value;

    payBtn.disabled = true;
    cancelBtn.disabled = true;
    payBtn.textContent = 'Processing...';
    errorDiv.style.display = 'none';
    successDiv.style.display = 'none';

    try {
        let totalAmount = 0;
        pendingOrders.forEach(order => totalAmount += order.total);

        const response = await fetch(`${API_BASE}/payments/process`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                order_id: pendingOrders[0].id,
                amount: totalAmount,
                card_number: cardNumber
            })
        });

        const data = await response.json();

        if (response.ok) {
            successDiv.textContent = `Payment successful! Transaction ID: ${data.transaction_id}`;
            successDiv.style.display = 'block';

            setTimeout(() => {
                closePaymentModal();
                cart = [];
                appliedDiscountCode = null;
                pendingOrders = [];
                updateCartDisplay();
                loadOrders();
                loadProducts();
                alert('Payment completed successfully!');
            }, 2000);
        } else {
            errorDiv.textContent = `Payment failed: ${data.error || 'Unknown error'}`;
            errorDiv.style.display = 'block';
            payBtn.disabled = false;
            cancelBtn.disabled = false;
            payBtn.textContent = 'Pay Now';
        }
    } catch (error) {
        errorDiv.textContent = `Payment failed: ${error.message}`;
        errorDiv.style.display = 'block';
        payBtn.disabled = false;
        cancelBtn.disabled = false;
        payBtn.textContent = 'Pay Now';
    }
}

async function loadOrders() {
    if (!username || username === 'guest') {
        document.getElementById('orders-list').innerHTML = '<p>Log in to see orders</p>';
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/orders`);
        const orders = await response.json();

        const ordersList = document.getElementById('orders-list');

        if (orders.length === 0) {
            ordersList.innerHTML = '<p>No orders yet</p>';
            return;
        }

        const userOrders = orders.filter(order => order.user_id === CURRENT_USER);

        if (userOrders.length === 0) {
            ordersList.innerHTML = '<p>No orders yet</p>';
            return;
        }

        let html = '';
        userOrders.reverse().forEach(order => {
            const product = products[order.product_id];
            const productName = product ? product.name : order.product_id;

            html += `
                <div style="border: 1px solid #000; padding: 15px; margin: 10px 0;">
                    <p><strong>Order ${order.id}</strong></p>
                    <p>Product: ${productName}</p>
                    <p>Quantity: ${order.quantity}</p>
                    <p>Subtotal: ${order.subtotal.toFixed(2)} CHF</p>
                    <p>Discount: -${order.discount.toFixed(2)} CHF</p>
                    <p><strong>Total: ${order.total.toFixed(2)} CHF</strong></p>
                    <p>Status: ${order.status}</p>
                </div>
            `;
        });

        ordersList.innerHTML = html;

    } catch (error) {
        console.error('Error loading orders:', error);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('current-user').textContent = `${USER_DISPLAY_NAME}`;

    loadProducts();
    loadOrders();
    setInterval(loadOrders, 5000);
});
