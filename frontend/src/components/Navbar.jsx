import { Link, NavLink } from "react-router-dom";
import { useCart } from "../context/CartContext";

const menuItems = [
    { to: "/", label: "Trang chu" },
    { to: "/cart", label: "Gio hang" },
    { to: "/login", label: "Dang nhap" },
];

export default function Navbar() {
    const { totalItems } = useCart();

    return (
        <header className="topbar">
            <div className="topbar__promo">Freeship don tu 149K | Hoan xu moi ngay | Flash Sale 0h</div>
            <div className="topbar__main container">
                <Link to="/" className="brand">
                    <span className="brand__logo">M</span>
                    <span className="brand__text">MarketVN</span>
                </Link>

                <form className="search" onSubmit={(e) => e.preventDefault()}>
                    <input placeholder="Tim san pham, thuong hieu, danh muc..." aria-label="search" />
                    <button type="submit">Tim</button>
                </form>

                <nav className="menu">
                    {menuItems.map((item) => (
                        <NavLink
                            key={item.to}
                            to={item.to}
                            className={({ isActive }) => (isActive ? "menu__link active" : "menu__link")}
                        >
                            {item.label}
                        </NavLink>
                    ))}
                    <Link to="/cart" className="cart-chip">
                        Gio ({totalItems})
                    </Link>
                </nav>
            </div>
        </header>
    );
}
