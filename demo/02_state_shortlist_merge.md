# Demo 2 - State across turns: shortlist quantities merge

Adds 2 then 3 more of FST-HB-M12X50 (merges to 5), adds CBL-PVC-25, then view_shortlist shows 2 lines / 6 units.

Provider: Groq (`openai/gpt-oss-20b`), local embeddings (`all-MiniLM-L6-v2`).

```text
┌─────────────────────────────────────────────────────────────────┐
│  Product Catalog Agent                                          │
│  Hybrid search · quantity-merged shortlist · multi-turn memory  │
└─────────────────────────────────────────────────────────────────┘
Model openai/gpt-oss-20b  ·  Type exit to quit

You: 
  → tool search_products({"query": "FST-HB-M12X50"})
  ← search_products: {"status": "auto_selected", "product": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "category": "Fasteners", "price": 1.85, "currency": "MYR", "uom": "PCS", "stock": 420, "description": "Grade 8.8 zinc-plated hexagon head bolt, coarse thread, 50mm shank."}, "score": 0.984…
  → tool add_to_shortlist({"product_id": "P-0001", "quantity": 2})
  ← add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 2}, "quantity_in_shortlist": 2, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x2 is in the shortlist."}
✅ Added 2 × Hex Bolt M12 x 50 mm (P‑0001) to your shortlist.  
Current shortlist: 2 × Hex Bolt M12 x 50 mm (P‑0001).

You: 
  → tool search_products({"query": "FST-HB-M12X50"})
  ← search_products: {"status": "auto_selected", "product": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "category": "Fasteners", "price": 1.85, "currency": "MYR", "uom": "PCS", "stock": 420, "description": "Grade 8.8 zinc-plated hexagon head bolt, coarse thread, 50mm shank."}, "score": 0.984…
  → tool add_to_shortlist({"product_id": "P-0001", "quantity": 3})
  ← add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 3}, "quantity_in_shortlist": 5, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x5 is in the shortlist."}
✅ Updated: Hex Bolt M12 x 50 mm (P‑0001) now has 5 pcs in your shortlist.

You: 
  → tool search_products({"query": "CBL-PVC-25"})
  ← search_products: {"status": "auto_selected", "product": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "category": "Cables & Wiring", "price": 1.75, "currency": "MYR", "uom": "MTR", "stock": 2600, "description": "Single core PVC insulated copper cable, 2.5 sq mm, 450/750V."}, "score": 0.9813, "mes…
  → tool add_to_shortlist({"product_id": "P-0011", "quantity": 1})
  ← add_to_shortlist: {"status": "added", "item": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 1}, "quantity_in_shortlist": 1, "shortlist_items": 2, "message": "PVC Cable 2.5mm (P-0011) x1 is in the shortlist."}
✅ Added 1 × PVC Cable 2.5 mm (P‑0011) to your shortlist.  
Current shortlist: 5 × Hex Bolt M12 x 50 mm (P‑0001), 1 × PVC Cable 2.5 mm (P‑0011).

You: 
  → tool view_shortlist({})
  ← view_shortlist: {"status": "ok", "items": [{"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 5}, {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 1}], "total_items": 2, "total_quantity": 6, "mes…
**Your shortlist**

| # | Product | Code | Unit | Price | Quantity |
|---|---------|------|------|-------|----------|
| 1 | Hex Bolt M12 x 50 mm | P‑0001 | PCS | MYR 1.85 | 5 |
| 2 | PVC Cable 2.5 mm | P‑0011 | MTR | MYR 1.75 | 1 |

**Totals**  
- 2 product lines  
- 6 units in total  

Let me know if you’d like to add, remove, or adjust anything.

You:
```
