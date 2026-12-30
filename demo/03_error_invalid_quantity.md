# Demo 3 - Error cases handled gracefully

Invalid quantity (0) rejected by add_to_shortlist; unknown id P-9999 rejected by get_product_details. Both explained to the user without a crash.

Provider: Groq (`openai/gpt-oss-120b`), local embeddings (`all-MiniLM-L6-v2`).

```text
Product catalog agent. Type 'exit' to quit.

You:   -> tool add_to_shortlist({"product_id": "P-0001", "quantity": 0})
  <- add_to_shortlist: {"status": "invalid_quantity", "message": "Invalid quantity 0. Quantity must be a whole number of 1 or more. Ask the user how many they want."}
Agent: I’m sorry, but the quantity 0 isn’t valid—quantities must be a whole number of 1 or more. How many of product P‑0001 would you like to add?

You:   -> tool get_product_details({"product_id": "P-9999"})
  <- get_product_details: {"status": "not_found", "message": "I could not find a product with id \"P-9999\" in the catalog. Please check the id or search again."}
Agent: I couldn’t locate a product with the ID **P‑9999**. Could you double‑check the ID or let me know what you’re looking for so I can search for it?

You:
```
