# Demo 1 - Ambiguous search: multiple matches -> clarification -> selection

Query: "I need a hex bolt, M12 x 50mm" -> tool asks 5 options -> user picks P-0001 -> details -> quantity 10 -> added.

Provider: Groq (`openai/gpt-oss-120b`), local embeddings (`all-MiniLM-L6-v2`).

```text
Product catalog agent. Type 'exit' to quit.

You:   -> tool search_products({"query": "hex bolt M12 x 50mm"})
  <- search_products: {"status": "needs_clarification", "question": "Found 5 possible matches for \"hex bolt M12 x 50mm\". Which one did you mean?", "options": [{"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "category": "Fasteners", "price": 1.85, "currency": "MYR", "uom": "PCS", "stock": 420}, ...
Agent: Found 5 possible matches for **ΓÇ£hex bolt M12 x 50mmΓÇ¥**. Which one did you mean?

1. **P-0001** ΓÇô FST-HB-M12X50 ΓÇô Hex Bolt M12 x 50mm ΓÇô MYRΓÇ»1.85ΓÇ»PCS  
2. **P-0002** ΓÇô FST-HB-M12X50-HD ΓÇô Hex Bolt M12 x 50mm HD ΓÇô MYRΓÇ»2.65ΓÇ»PCS  
3. **P-0003** ΓÇô FST-HB-M10X40 ΓÇô Hex Bolt M10 x 40mm ΓÇô MYRΓÇ»1.40ΓÇ»PCS  
4. **P-0009** ΓÇô FST-HB-M16X80 ΓÇô Hex Bolt M16 x 80mm ΓÇô MYRΓÇ»4.10ΓÇ»PCS  
5. **P-0004** ΓÇô FST-HN-M12 ΓÇô Hex Nut M12 ΓÇô MYRΓÇ»0.35ΓÇ»PCS  

Please reply with the option number (1ΓÇæ5) you want.

You:   -> tool get_product_details({"product_id": "P-0001"})
  <- get_product_details: {"status": "ok", "product": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "category": "Fasteners", "price": 1.85, "currency": "MYR", "uom": "PCS", "stock": 420, "description": "Grade 8.8 zinc-plated hexagon head bolt, coarse thread, 50mm shank."}, "message": "Selected Hex ...
Agent: How manyΓÇ»pcs of **Hex Bolt M12ΓÇ»xΓÇ»50ΓÇ»mm (P-0001)** would you like to add?

You:   -> tool add_to_shortlist({"product_id": "P-0001", "quantity": 10})
  <- add_to_shortlist: {"status": "added", "item": {"id": "P-0001", "code": "FST-HB-M12X50", "name": "Hex Bolt M12 x 50mm", "uom": "PCS", "price": 1.85, "quantity": 10}, "quantity_in_shortlist": 10, "shortlist_items": 1, "message": "Hex Bolt M12 x 50mm (P-0001) x10 is in the shortlist."}
Agent: Added **10ΓÇ»pcs** of **Hex Bolt M12ΓÇ»xΓÇ»50ΓÇ»mm (P-0001)** to your shortlist. Let me know if youΓÇÖd like anything else or want to view the shortlist.

You:
```
