import Link from "next/link";

import { Button } from "@/components/ui/Button";

const ITEMS = [
  { icon: "❄️", title: "Streak Freeze", detail: "Protect your streak if you miss a day.", price: "200" },
  { icon: "❤️", title: "Refill Hearts", detail: "Fill up instantly instead of waiting.", price: "350" },
  { icon: "⏰", title: "Double or Nothing", detail: "Wager your streak for a bigger reward.", price: "100" },
];

export default function ShopPage() {
  return (
    <div className="page">
      <h1>Shop</h1>
      <div className="rail-card super-card" style={{ marginBottom: 20 }}>
        <div className="super-owl" aria-hidden="true">
          🦉
        </div>
        <h2 style={{ marginTop: 0 }}>Super Duolingo</h2>
        <p>Unlimited hearts, no ads, and legendary practice.</p>
        <Button type="button" disabled>
          Coming soon
        </Button>
      </div>
      <div className="shop-grid">
        {ITEMS.map((item) => (
          <div key={item.title} className="card shop-item">
            <div className="shop-item-icon" style={{ background: "var(--duo-blue-soft)" }} aria-hidden="true">
              {item.icon}
            </div>
            <div style={{ flex: 1 }}>
              <h3>{item.title}</h3>
              <p>{item.detail}</p>
            </div>
            <Button type="button" variant="secondary" disabled>
              {item.price} 💎
            </Button>
          </div>
        ))}
      </div>
      <p style={{ marginTop: 24 }}>
        <Link href="/learn" className="rail-link">
          Back to learn
        </Link>
      </p>
    </div>
  );
}
