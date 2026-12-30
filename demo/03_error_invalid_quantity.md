# Demo 3 - Error cases handled gracefully

Invalid quantity (0) rejected by add_to_shortlist; unknown id P-9999 rejected by get_product_details. Both explained to the user without a crash.

Provider: Groq (`openai/gpt-oss-120b`), local embeddings (`all-MiniLM-L6-v2`).

```text
Product catalog agent. Type 'exit' to quit.

You:   -> tool add_to_shortlist({"product_id": "FST-HB-M12X50", "quantity": 0})
  <- add_to_shortlist: {"status": "invalid_quantity", "message": "Invalid quantity 0. Quantity must be a whole number of 1 or more. Ask the user how many they want."}
Agent: IΓÇÖm sorry, the quantity must be at leastΓÇ»1. How many of the **FSTΓÇæHBΓÇæM12X50** would you like to add to your shortlist?

You:   -> tool get_product_details({"product_id": "P-9999"})
  <- get_product_details: {"status": "not_found", "message": "I could not find a product with id \"P-9999\" in the catalog. Please check the id or search again."}
Agent: IΓÇÖm sorry, that product ID wasnΓÇÖt found. Could you doubleΓÇæcheck the ID or let me know what youΓÇÖre looking for so I can search for it?

You:
```
