# StockPilot Quick Start (no technical knowledge needed)

## Start the app

Right-click `scripts/start.ps1` and choose **Run with PowerShell**, or run:

```powershell
.\scripts\start.ps1
```

Wait until it says "StockPilot is ready". Your browser will open automatically.

If it does not open, go to **http://localhost:5173** yourself.

## Log in

```
Owner:   demo@example.com / Str0ngPass!123
Manager: manager@example.com / Str0ngPass!123
```

You will see a dashboard with real example data already loaded.

**Important:** for security, a user cannot approve their own request. Demo requests were created by the manager, so log in as `demo@example.com` to approve them in **Approvals**. If you create a request yourself, log out and log in as the other user to approve it.

## A normal day in StockPilot (step by step)

1. **Dashboard** – see how many products, suppliers, warehouses and alerts you have. Use the date boxes or warehouse dropdown to filter.
2. **Categories** – add groups like "Furniture". A category is just a label that helps you find products.
3. **Products** – select a category, type a product name, a variant name (e.g. "16GB"), a cost and click **Add product**. The system creates a unique SKU automatically.
4. **Warehouses** – add a warehouse. The "Default" location is simply its first shelf/bin. Add more locations if you need them.
5. **Inventory** – use:
   - **Receive stock** for goods that arrive without a purchase order.
   - **Adjust stock** when a count differs (positive adds, negative removes).
   - **Transfer stock** when moving goods between warehouses.
6. **Stock Monitoring** – shows low stock, out of stock, slow-moving and dead stock. Click **Recalculate** after new movements.
7. **Suppliers** – add who you buy from and their payment/lead times.
8. **Requisitions** – request stock. Then **Approvals** lets a manager approve or reject it.
9. **Purchase Orders** – create an order, submit it, approve it, send it.
10. **Goods Receiving** – when a supplier delivers, record how many items arrived, were rejected or were damaged. Stock updates automatically.
11. **Invoices** – record the supplier bill. The system flags quantity/price mismatches.
12. **Payments** – record full or partial payments.
13. **Reports** – view or download stock, purchasing and supplier reports as CSV, Excel or PDF.

## Common words

| Word | Meaning |
|---|---|
| SKU | Unique product code, generated for each variant |
| Variant | A version of a product, e.g. Laptop 8GB vs 16GB |
| Location | A shelf/bin inside a warehouse |
| Available stock | On hand minus reserved |
| Reorder point | When to order again: average daily demand × supplier lead time + safety stock |
| Dead stock | Stock not issued for 90+ days |
| GRN | Goods Received Note – a supplier delivery record |
| Idempotency key | A safety code that stops the same delivery/payment being entered twice |

## Need help?

- Full guide: `docs/DEVELOPMENT_GUIDE.md`
- Reports: `docs/API_DOCUMENTATION.md`
- Security: `docs/SECURITY.md`
