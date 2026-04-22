import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { addToCart, getProductDetail, getReviews } from "../services/api";
import { useCart } from "../context/CartContext";

function formatPrice(price) {
    if (price === null || price === undefined) return "Lien he";
    return new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(Number(price));
}

export default function ProductPage() {
    const { productId } = useParams();
    const [product, setProduct] = useState(null);
    const [reviews, setReviews] = useState([]);
    const [loading, setLoading] = useState(true);
    const { setCartItems } = useCart();

    useEffect(() => {
        async function loadData() {
            try {
                setLoading(true);
                const [productData, reviewData] = await Promise.all([
                    getProductDetail(productId),
                    getReviews(productId),
                ]);
                setProduct(productData);
                setReviews(reviewData);
            } finally {
                setLoading(false);
            }
        }

        loadData().catch(() => {
            setProduct(null);
            setReviews([]);
            setLoading(false);
        });
    }, [productId]);

    async function handleAddToCart() {
        if (!product) return;
        try {
            await addToCart({ customer_id: 100, product_id: product.product_id, quantity: 1 });
            setCartItems((prev) => [
                { product_id: product.product_id, quantity: 1, product_name: product.product_name },
                ...prev,
            ]);
            window.alert("Da them vao gio hang");
        } catch (error) {
            window.alert("Khong the them vao gio");
        }
    }

    if (loading) return <main className="container page">Dang tai chi tiet san pham...</main>;
    if (!product) return <main className="container page">Khong tim thay san pham.</main>;

    const gallery = Array.isArray(product.images) ? product.images : [];
    const mainImage = gallery[0]?.large_url || gallery[0]?.medium_url || gallery[0]?.base_url || "https://placehold.co/700x700/f4f4f4/888?text=Product";

    return (
        <main className="container page">
            <section className="product-detail">
                <div className="product-detail__media">
                    <img src={mainImage} alt={product.product_name} />
                    <div className="thumb-row">
                        {gallery.slice(0, 5).map((img, idx) => (
                            <img key={idx} src={img.small_url || img.thumbnail_url || img.base_url} alt="thumb" />
                        ))}
                    </div>
                </div>

                <div className="product-detail__info">
                    <p className="seller-label">Thuong hieu: {product?.seller?.seller_name || "Dang cap nhat"}</p>
                    <h1>{product.product_name}</h1>
                    <p className="rating-row">{product.rating_average || 0}/5 | {product.review_count || 0} danh gia | {product.quantity_sold || 0} da ban</p>
                    <p className="price-main">{formatPrice(product.price)}</p>
                    <p className="desc">{product.short_description || product.description || "Chua co mo ta."}</p>
                    <div className="action-row">
                        <button className="btn" onClick={handleAddToCart}>Them vao gio</button>
                        <button className="btn btn--ghost">Mua ngay</button>
                    </div>
                </div>
            </section>

            <section className="section">
                <div className="section__heading">
                    <h2>Danh gia nguoi mua</h2>
                    <p>Tong hop feedback nhu giao dien san lon</p>
                </div>
                <div className="review-list">
                    {reviews.slice(0, 12).map((review) => (
                        <article key={review.review_id} className="review-item">
                            <strong>{review?.customer?.full_name || "Nguoi mua"}</strong>
                            <p>{"★".repeat(Math.max(1, review.rating || 1))}</p>
                            <p>{review.title || review.content || "Danh gia tich cuc"}</p>
                        </article>
                    ))}
                    {reviews.length === 0 ? <p>Chua co danh gia.</p> : null}
                </div>
            </section>
        </main>
    );
}
