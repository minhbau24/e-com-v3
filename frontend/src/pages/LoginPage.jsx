import { useState } from "react";
import { login } from "../services/api";

export default function LoginPage() {
    const [customerId, setCustomerId] = useState("100");
    const [status, setStatus] = useState("");

    async function handleSubmit(event) {
        event.preventDefault();
        try {
            const result = await login(customerId);
            localStorage.setItem("access_token", result.access);
            localStorage.setItem("refresh_token", result.refresh);
            localStorage.setItem("customer_id", String(customerId));
            setStatus("Dang nhap thanh cong. Token da duoc luu.");
        } catch (error) {
            setStatus("Dang nhap that bai. Kiem tra customer_id.");
        }
    }

    return (
        <main className="container page page--auth">
            <section className="auth-card">
                <h1>Dang nhap tai khoan</h1>
                <p>Dung customer_id de test nhanh luong mua sam.</p>

                <form onSubmit={handleSubmit} className="auth-form">
                    <label htmlFor="customer-id">Customer ID</label>
                    <input
                        id="customer-id"
                        value={customerId}
                        onChange={(event) => setCustomerId(event.target.value)}
                        placeholder="Vi du: 100"
                    />
                    <button type="submit" className="btn">Dang nhap</button>
                </form>

                {status ? <p className="auth-status">{status}</p> : null}
            </section>
        </main>
    );
}
