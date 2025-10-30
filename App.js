[cite_start]// [cite: 197, 198, 199, 200, 201, 202, 203, 204, 205]
import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [trendingProducts, setTrendingProducts] = useState({});

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws');

    ws.onopen = () => {
      console.log('Connected to WebSocket');
    };

    ws.onmessage = (event) => {
      const alert = JSON.parse(event.data);
      console.log('Received alert:', alert);
      setTrendingProducts(prevProducts => ({
        ...prevProducts,
        [alert.product_id]: alert
      }));
    };

    ws.onclose = () => {
      console.log('Disconnected from WebSocket');
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    // Cleanup on component unmount
    return () => {
      ws.close();
    };
  }, []);

  const productList = Object.values(trendingProducts);

  return (
    <div className="App">
      <h1>📈 Real-time Herd Behavior Dashboard</h1>
      <div className="trending-container">
        <h2>🔥 Trending Now</h2>
        {productList.length > 0 ? (
          <ul className="trending-list">
            {productList.map(product => (
              <li key={product.product_id} className="trending-item">
                <span className="product-id">Product: {product.product_id}</span>
                <span className="product-stats">
                  <span>Count (1 min): {product.current_count}</span>
                  <span>Z-Score: {product.z_score}</span>
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="no-trends">Waiting for trending products...</p>
        )}
      </div>
    </div>
  );
}

export default App;