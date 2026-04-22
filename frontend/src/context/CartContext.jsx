import { createContext, useContext, useMemo, useState } from "react";

const CartContext = createContext(null);

export function CartProvider({ children }) {
    const [cartItems, setCartItems] = useState([]);

    const summary = useMemo(() => {
        const totalItems = cartItems.reduce((sum, item) => sum + (item.quantity || 0), 0);
        return { totalItems };
    }, [cartItems]);

    const value = {
        cartItems,
        setCartItems,
        totalItems: summary.totalItems,
    };

    return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart() {
    const context = useContext(CartContext);
    if (!context) {
        throw new Error("useCart must be used within CartProvider");
    }
    return context;
}
