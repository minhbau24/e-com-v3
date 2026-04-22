import { useEffect, useMemo, useState } from "react";
import ProductCard from "../components/ProductCard";
import RecommendSection from "../components/RecommendSection";
import { addToCart, getCategories, getFlashSale, getTopSelling } from "../services/api";
import { useCart } from "../context/CartContext";

const DEAL_END_HOUR = 24;

function getRemainingSeconds() {
    const now = new Date();
    const target = new Date(now);
    target.setHours(DEAL_END_HOUR, 0, 0, 0);
    if (target <= now) target.setDate(target.getDate() + 1);
    return Math.max(0, Math.floor((target.getTime() - now.getTime()) / 1000));
}

function formatCountdown(totalSeconds) {
    const h = Math.floor(totalSeconds / 3600).toString().padStart(2, "0");
    const m = Math.floor((totalSeconds % 3600) / 60).toString().padStart(2, "0");
    const s = Math.floor(totalSeconds % 60).toString().padStart(2, "0");
    return `${h}:${m}:${s}`;
}

export default function HomePage() {
    const [categories, setCategories] = useState([]);
    const [flashSale, setFlashSale] = useState([]);
    const [topSelling, setTopSelling] = useState([]);
    const [secondsLeft, setSecondsLeft] = useState(getRemainingSeconds());
    const { setCartItems } = useCart();

    useEffect(() => {
        const timer = setInterval(() => setSecondsLeft(getRemainingSeconds()), 1000);
        return () => clearInterval(timer);
    }, []);

    useEffect(() => {
        async function loadHomeData() {
            const [categoryData, flashData, topData] = await Promise.all([
                getCategories(),
                getFlashSale(8),
                getTopSelling(12),
            ]);
            setCategories(categoryData);
            setFlashSale(flashData);
            setTopSelling(topData);
        }

        loadHomeData().catch(() => {
            setCategories([]);
            setFlashSale([]);
            setTopSelling([]);
        });
    }, []);

    async function handleAddToCart(product) {
        try {
            await addToCart({ customer_id: 100, product_id: product.product_id, quantity: 1 });
            const item = { product_id: product.product_id, quantity: 1, product_name: product.product_name };
            setCartItems((prev) => [item, ...prev]);
        } catch (error) {
            window.alert("Them vao gio that bai. Vui long thu lai.");
        }
    }

    const heroSlides = useMemo(
        () => [
            { title: "Dai tiec dien may", subtitle: "Deal gia soc den 50%" },
            { title: "Thuong hieu chinh hang", subtitle: "Bao hanh minh bach" },
            { title: "Giao nhanh 2h", subtitle: "Thanh pho lon toan quoc" },
        ],
        []
    );

    return (
        <main className="container main-layout">
            <section className="hero-market">
                {heroSlides.map((slide, idx) => (
                    <article key={slide.title} className="hero-market__card" style={{ animationDelay: `${idx * 120}ms` }}>
                        <p>{slide.subtitle}</p>
                        <h1>{slide.title}</h1>
                        <button className="btn">Xem ngay</button>
                    </article>
                ))}
            </section>

            <section className="section">
                <div className="section__heading">
                    <h2>Danh muc noi bat</h2>
                    <p>Bo cuc quen thuoc nhu cac san lon, de tim nhanh</p>
                </div>
                <div className="category-grid">
                    {categories.map((cat) => (
                        <article key={cat.category_id} className="category-card">
                            <span>{cat.category_name?.slice(0, 2).toUpperCase() || "DM"}</span>
                            <p>{cat.category_name}</p>
                        </article>
                    ))}
                </div>
            </section>

            <section className="section section--flash">
                <div className="section__heading section__heading--inline">
                    <h2>Flash Sale</h2>
                    <p>Ket thuc sau: <strong>{formatCountdown(secondsLeft)}</strong></p>
                </div>
                <div className="product-grid">
                    {flashSale.map((product) => (
                        <ProductCard key={product.product_id} product={product} badge="Flash" onAddToCart={handleAddToCart} />
                    ))}
                </div>
            </section>

            <RecommendSection userId={100} onAddToCart={handleAddToCart} />

            <section className="section">
                <div className="section__heading">
                    <h2>Top ban chay</h2>
                    <p>Hang dang xu huong tren san</p>
                </div>
                <div className="product-grid">
                    {topSelling.map((product, index) => (
                        <ProductCard
                            key={product.product_id}
                            product={product}
                            badge={index < 3 ? `Top ${index + 1}` : ""}
                            onAddToCart={handleAddToCart}
                        />
                    ))}
                </div>
            </section>
        </main>
    );
}
