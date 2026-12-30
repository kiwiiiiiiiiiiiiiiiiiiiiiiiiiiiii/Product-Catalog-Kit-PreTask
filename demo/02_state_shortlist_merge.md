# Demo 2 - State across turns: shortlist quantities merge

Adds 2 then 3 more of FST-HB-M12X50 (merges to 5), adds CBL-PVC-25, then view_shortlist shows 2 lines / 6 units.

Provider: Groq (`openai/gpt-oss-120b`), local embeddings (`all-MiniLM-L6-v2`).

```text
Product catalog agent. Type 'exit' to quit.

You:   -> tool search_products({"query": "FST-HB-M12X50"})
  <- search_products: {"status": "auto_selected", "product": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "category": "Fasteners", "price": 1.85, "currency": "MYR", "uom": "PCS", "stock": 420, "description": "Grade 8.8 zinc-plated hexagon head bolt, coarse thread, 50mm shank."}, "score": 0.984...
  -> tool add_to_shortlist({"product_id": "P-0001", "quantity": 2})
  <- add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 2}, "quantity_in_shortlist": 2, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x2 is in the shortlist."}
Agent: Added 2 × Hex Bolt M12 x 50 mm (P‑0001) to your shortlist. Your current shortlist now has:

- Hex Bolt M12 x 50 mm (P‑0001) × 2  

Let me know if you’d like to add anything else or view the shortlist.

You:   -> tool add_to_shortlist({"product_id": "P-0001", "quantity": 3})
  <- add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 3}, "quantity_in_shortlist": 5, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x5 is in the shortlist."}
Agent: Added 3 more × Hex Bolt M12 x 50 mm (P‑0001). Your shortlist now totals **5 pcs** of this item. Let me know if you’d like to add anything else or view the shortlist.

You:   -> tool search_products({"query": "CBL-PVC-25"})
  <- search_products: {"status": "auto_selected", "product": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "category": "Cables & Wiring", "price": 1.75, "currency": "MYR", "uom": "MTR", "stock": 2600, "description": "Single core PVC insulated copper cable, 2.5 sq mm, 450/750V."}, "score": 0.9813, "mes...
  -> tool add_to_shortlist({"product_id": "P-0011", "quantity": 1})
  <- add_to_shortlist: {"status": "added", "item": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 1}, "quantity_in_shortlist": 1, "shortlist_items": 2, "message": "PVC Cable 2.5mm (P-0011) x1 is in the shortlist."}
Agent: Added 1 × PVC Cable 2.5 mm (P‑0011) to your shortlist. Your current shortlist:

- Hex Bolt M12 x 50 mm (P‑0001) × 5  
- PVC Cable 2.5 mm (P‑0011) × 1  

Anything else you’d like to add or view?

You:   -> tool view_shortlist({})
  <- view_shortlist: {"status": "ok", "items": [{"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 5}, {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 1}], "total_items": 2, "total_quantity": 6, "mes...
Agent: **Your Shortlist**

| Product (ID) | Description | Unit Price (MYR) | Qty | Sub‑total (MYR) |
|--------------|-------------|------------------|-----|----------------|
| P‑0001 | Hex Bolt M12 x 50 mm | 1.85 PCS | 5 | 9.25 |
| P‑0011 | PVC Cable 2.5 mm | 1.75 MTR | 1 | 1.75 |
| **Total** | | | **6** | **11.00** |

Let me know if you’d like to adjust quantities, add more items, or proceed further.

You:
```
