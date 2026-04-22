const API_BASE = import.meta.env.VITE_API_BASE || "";
console.log(API_BASE);

async function request(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {}),
        },
        ...options,
    });

    if (!response.ok) {
        const text = await response.text();
        throw new Error(text || `Request failed: ${response.status}`);
    }

    return response.json();
}

function normalizeList(payload) {
    if (Array.isArray(payload)) return payload;
    if (Array.isArray(payload?.results)) return payload.results;
    return [];
}

export async function getCategories() {
    const data = await request("/api/products/categories/");
    return normalizeList(data).slice(0, 12);
}

export async function getProducts(params = "") {
    const data = await request(`/api/products/${params}`);
    return normalizeList(data);
}

export async function getTopSelling(limit = 12) {
    const data = await request(`/api/products/top-selling/?limit=${limit}`);
    return normalizeList(data);
}

export async function getFlashSale(limit = 8) {
    const data = await request(`/api/products/flash-sale/?limit=${limit}`);
    return normalizeList(data);
}

export async function getProductDetail(productId) {
    return request(`/api/products/${productId}/`);
}

export async function getReviews(productId) {
    const data = await request(`/api/products/${productId}/reviews/`);
    return normalizeList(data);
}

export async function getRecommendations(userId = 100, limit = 10) {
    return request(`/api/recommend/?user_id=${userId}&limit=${limit}`);
}

export async function getProductsByIds(ids) {
    return request("/api/products/by-ids/", {
        method: "POST",
        body: JSON.stringify({ ids }),
    });
}

export async function login(customerId) {
    return request("/api/users/login/", {
        method: "POST",
        body: JSON.stringify({ customer_id: Number(customerId) }),
    });
}

export async function getCart(customerId) {
    const data = await request(`/api/orders/cart/?customer_id=${customerId}`);
    return normalizeList(data);
}

export async function addToCart(payload) {
    return request("/api/orders/cart/", {
        method: "POST",
        body: JSON.stringify(payload),
    });
}

export async function checkout(customerId) {
    return request("/api/orders/checkout/", {
        method: "POST",
        body: JSON.stringify({ customer_id: customerId }),
    });
}
