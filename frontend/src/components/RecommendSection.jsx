import { useEffect, useState } from "react";
import ProductCard from "./ProductCard";
import { getProducts, getProductsByIds, getRecommendations } from "../services/api";

export default function RecommendSection({ userId = 100, onAddToCart }) {
    const [loading, setLoading] = useState(true);
    const [products, setProducts] = useState([]);
    const [source, setSource] = useState("cold_start");

    useEffect(() => {
        async function loadData() {
            try {
                setLoading(true);
                const rec = await getRecommendations(userId, 10);
                setSource(rec.source || "cold_start");

                if (rec.product_ids?.length) {
                    const recommended = await getProductsByIds(rec.product_ids);
                    setProducts(Array.isArray(recommended) ? recommended : []);
                } else {
                    const fallback = await getProducts("?sort=best_seller");
                    setProducts(fallback.slice(0, 10));
                }
            } catch (error) {
                const fallback = await getProducts("?sort=best_seller");
                setProducts(fallback.slice(0, 10));
            } finally {
                setLoading(false);
            }
        }

        loadData();
    }, [userId]);

    return (
        <section className="section section--recommend">
            <div className="section__heading">
                <h2>Danh cho ban</h2>
                <p>{source === "rnn" ? "Goi y dua tren hanh vi mua sam" : "Top san pham duoc yeu thich"}</p>
            </div>

            {loading ? (
                <div className="skeleton-grid">
                    {Array.from({ length: 5 }).map((_, index) => (
                        <div key={index} className="skeleton-card" />
                    ))}
                </div>
            ) : (
                <div className="product-grid">
                    {products.map((product, index) => (
                        <ProductCard
                            key={product.product_id}
                            product={product}
                            badge={index < 3 ? "Goi y" : ""}
                            onAddToCart={onAddToCart}
                        />
                    ))}
                </div>
            )}
        </section>
    );
}
