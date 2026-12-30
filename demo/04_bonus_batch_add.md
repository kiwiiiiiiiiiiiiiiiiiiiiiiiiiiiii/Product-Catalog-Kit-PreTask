# Demo 4 (bonus) - Batch add: 5 of A and 3 of B in one turn

Adds 5 x FST-HB-M12X50 and 3 x CBL-PVC-25 in one user turn; searched ids stay eligible for the whole session, and the reducer keeps both quantities correct.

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
  → tool search_products({"query": "CBL-PVC-25"})
  ← search_products: {"status": "auto_selected", "product": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "category": "Cables & Wiring", "price": 1.75, "currency": "MYR", "uom": "MTR", "stock": 2600, "description": "Single core PVC insulated copper cable, 2.5 sq mm, 450/750V."}, "score": 0.9813, "mes…
  → tool add_to_shortlist({"product_id": "P-0001", "quantity": 5})
  ← add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 5}, "quantity_in_shortlist": 5, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x5 is in the shortlist."}
  → tool add_to_shortlist({"product_id": "P-0011", "quantity": 3})
  ← add_to_shortlist: {"status": "added", "item": {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 3}, "quantity_in_shortlist": 3, "shortlist_items": 2, "message": "PVC Cable 2.5mm (P-0011) x3 is in the shortlist."}
✅ Added 5 Hex Bolt M12 × 50 mm (P‑0001) and 3 PVC Cable 2.5 mm (P‑0011) to your shortlist.

You: 
  → tool view_shortlist({})
  ← view_shortlist: {"status": "ok", "items": [{"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 5}, {"id": "P-0011", "code": "CBL-PVC-25", "name": "PVC Cable 2.5mm", "uom": "MTR", "price": 1.75, "quantity": 3}], "total_items": 2, "total_quantity": 8, "mes…
**Shortlist**

| Product | Code | Qty | Unit | Unit Price | Total |
|---------|------|-----|------|------------|-------|
| Hex Bolt M12 × 50 mm | FST‑HB‑M12X50 | 5 | PCS | MYR 1.85 | MYR 9.25 |
| PVC Cable 2.5 mm | CBL‑PVC‑25 | 3 | MTR | MYR 1.75 | MYR 5.25 |

**Totals**

- 2 product lines  
- 8 units in total  
- Sub‑total: **MYR 14.50**

You:
```
