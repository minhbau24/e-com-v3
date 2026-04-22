import { useEffect, useState } from "react";
import { checkout, getCart } from "../services/api";
import { useCart } from "../context/CartContext";

export default function CartPage() {
    const customerId = 100;
    const [loading, setLoading] = useState(true);
    const [message, setMessage] = useState("");
    const { cartItems, setCartItems } = useCart();

    useEffect(() => {
        async function loadCart() {
            try {
                setLoading(true);
                const items = await getCart(customerId);
                setCartItems(items);
            } finally {
                setLoading(false);
            }
        }

        loadCart().catch(() => {
            setCartItems([]);
            setLoading(false);
        });
    }, [setCartItems]);

    async function handleCheckout() {
        try {
            const result = await checkout(customerId);
            setMessage(`Dat hang thanh cong. Ma don: ${result.order_id}`);
            const items = await getCart(customerId);
            setCartItems(items);
        } catch (error) {
            setMessage("Checkout that bai. Vui long thu lai.");
        }
    }

    return (
        <main className="container page">
            <section className="section">
                <div className="section__heading section__heading--inline">
                    <h1>Gio hang cua ban</h1>
                    <p>{cartItems.length} san pham</p>
                </div>

                {loading ? <p>Dang tai gio hang...</p> : null}

                <div className="cart-list">
                    {cartItems.map((item) => (
                        <article key={item.cart_session_id || `${item.product_id}-${item.added_at}`} className="cart-item">
                            <div>
                                <strong>San pham #{item.product_id}</strong>
                                <p>So luong: {item.quantity}</p>
                            </div>
                            <span className="cart-item__status">Dang trong gio</span>
                        </article>
                    ))}
                    {!loading && cartItems.length === 0 ? <p>Gio hang dang trong.</p> : null}
                </div>

                <div className="checkout-bar">
                    <button className="btn" onClick={handleCheckout} disabled={cartItems.length === 0}>
                        Thanh toan
                    </button>
                    {message ? <p>{message}</p> : null}
                </div>
            </section>
        </main>
    );
}
