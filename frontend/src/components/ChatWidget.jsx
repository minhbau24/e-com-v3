import React, { useState, useRef, useEffect } from "react";

import { Link } from "react-router-dom";

const ChatWidget = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: "bot", text: "Xin chào! Tôi có thể giúp gì cho bạn hôm nay?", products: [] }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost";

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isOpen]);

  const toggleChat = () => setIsOpen(!isOpen);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { role: "user", text: userMsg }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE}/api/recommend/chat/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: userMsg }),
      });
      if (!response.ok) throw new Error("Network response was not ok");
      const data = await response.json();
      const { text, products } = data;
      
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: text || "Xin lỗi, tôi không thể xử lý yêu cầu lúc này.", products: products || [] }
      ]);
    } catch (error) {
      console.error("Chat error:", error);
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Xin lỗi, đã xảy ra lỗi kết nối.", products: [] }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      handleSend();
    }
  };

  return (
    <div className="chat-widget-container">
      {isOpen && (
        <div className="chat-window">
          <div className="chat-header">
            <h4>Trợ lý mua sắm Tiki</h4>
            <button className="chat-close-btn" onClick={toggleChat}>×</button>
          </div>
          <div className="chat-messages">
            {messages.map((msg, index) => (
              <div key={index} className={`chat-message ${msg.role}`}>
                <div className="chat-bubble">{msg.text}</div>
                {msg.products && msg.products.length > 0 && (
                  <div className="chat-products">
                    {msg.products.map((p) => (
                      <Link to={`/product/${p.id}`} key={p.id} className="chat-product-card" onClick={() => setIsOpen(false)}>
                        <div className="chat-product-info">
                          <p className="chat-product-name">{p.name}</p>
                          <p className="chat-product-price">{p.price.toLocaleString("vi-VN")} ₫</p>
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="chat-message bot">
                <div className="chat-bubble loading">Đang trả lời...</div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
          <div className="chat-input-area">
            <input
              type="text"
              placeholder="Nhập tin nhắn..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
            />
            <button onClick={handleSend} disabled={isLoading || !input.trim()}>
              Gửi
            </button>
          </div>
        </div>
      )}

      <button className={`chat-fab ${isOpen ? 'active' : ''}`} onClick={toggleChat}>
        {isOpen ? "×" : "💬"}
      </button>
    </div>
  );
};

export default ChatWidget;
