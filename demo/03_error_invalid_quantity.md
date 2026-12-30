# Demo 3 - Error cases handled gracefully

Invalid quantity (0) rejected by add_to_shortlist; unknown id P-9999 rejected by get_product_details. Both explained to the user without a crash.

Provider: Groq (`openai/gpt-oss-20b`), local embeddings (`all-MiniLM-L6-v2`).

```text
┌─────────────────────────────────────────────────────────────────┐
│  Product Catalog Agent                                          │
│  Hybrid search · quantity-merged shortlist · multi-turn memory  │
└─────────────────────────────────────────────────────────────────┘
Model openai/gpt-oss-20b  ·  Type exit to quit

You: 
  → tool add_to_shortlist({"product_id": "P-0001", "quantity": 0})
  ← add_to_shortlist: {"status": "invalid_quantity", "message": "Invalid quantity 0. Quantity must be a whole number of 1 or more. Ask the user how many they want."}
Sorry, the quantity must be at least 1. How many would you like to add?

You: 
  → tool get_product_details({"product_id": "P-9999"})
  ← get_product_details: {"status": "not_found", "message": "I could not find a product with id \"P-9999\" in the catalog. Please check the id or search again."}
I couldn’t find a product with id “P-9999”. Please double‑check the id or let me know what you’re looking for.

You:
```
