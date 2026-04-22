import { Link } from "react-router-dom";

function formatPrice(price) {
    if (price === null || price === undefined) return "Lien he";
    return new Intl.NumberFormat("vi-VN", { style: "currency", currency: "VND" }).format(Number(price));
}

export default function ProductCard({ product, badge, onAddToCart }) {
    const thumb = product.thumbnail || "https://placehold.co/300x300/f6f6f6/909090?text=Product";

    return (
        <article className="product-card">
            <Link to={`/product/${product.product_id}`} className="product-card__media">
                {badge ? <span className="product-card__badge">{badge}</span> : null}
                <img src={thumb} alt={product.product_name} loading="lazy" />
            </Link>

            <div className="product-card__body">
                <Link to={`/product/${product.product_id}`} className="product-card__name">
                    {product.product_name}
                </Link>
                <p className="product-card__meta">{product.category_name || "Danh muc"} | {product.seller_name || "Nha ban"}</p>
                <div className="product-card__price-row">
                    <strong>{formatPrice(product.price)}</strong>
                    <span>{product.quantity_sold || 0} da ban</span>
                </div>
                <button className="btn btn--ghost" onClick={() => onAddToCart(product)}>
                    Them vao gio
                </button>
            </div>
        </article>
    );
}
