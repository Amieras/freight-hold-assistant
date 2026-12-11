# Cost Estimate and Time Saved

## Cost model

The LLM provider is disabled by default. Do not report a cloud cost until a provider, model, measured input/output token counts, embedding strategy and current official price source are selected. Measure:
- input and output tokens per shipment question;
- embedding tokens per indexed page/chunk;
- cost per question and per customer message;
- daily cost at the expected message volume;
- retries, caching and OCR costs.

Use the provider's official pricing page and record the access date. Do not use a guessed price.

## Time saved template

Measure the after-time on the actual prototype and include human review.

| Step | Before (min) | After (min) |
|---|---:|---:|
| Open job system and identify shipment | 3 | measure |
| Search emails and tracker | 8 | measure |
| Review documents and procedures | 7 | measure |
| Calculate D&D and check movements | 5 | measure |
| Draft and review customer response | 5 | measure |
| **Total** | **28** | **measure** |

Time saved = before total - measured after total. Percentage saved = time saved / before total × 100. The 28-minute baseline is an illustrative assumption from the assignment workflow, not an observed company measurement.
