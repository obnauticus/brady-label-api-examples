---
name: check-work-order
description: Check a synthetic work order for a Brady printer workflow with Spoolstead. Use for sample barcode inspection, model lookup or drafting a Spoolstead proof request. No live generation or printing.
---

# Check a sample work order

Use the Spoolstead connector for the requested checks. Work with synthetic identifiers only. Never pass credentials, private records, file contents or customer data to the public tools. For a real production order, explain the field mapping with the synthetic example below and point to the [local CSV guide](https://spoolstead.com/guides/automate-brady-labels).

## Example

| Field | Sample text |
|---|---|
| Part | ASM-1042 |
| Serial | 00018492 |
| Revision | C |
| Request ID | wo-10482-00018492-label |

- For a model check, use `lookup_brady_printer` with the model name alone. Report a missing model honestly. A driver guide cannot verify hardware.
- For an example PDF, use `get_sample_label` with `assembly`, `lot` or `package`. Return the fixed sample link, barcode type and expected scan. Explain when the fixed sample differs from the example being discussed.
- For a draft, use `prepare_brady_label_request` with the four sample fields. Preserve serial digits as text. Ask for any missing synthetic field. Show the request ID, JSON body and submission state. Mark it as a draft.
- For REST integration or retries, use `get_spoolstead_label_workflow`. Describe polling when a request is pending and using the same key and body to retry one operation. Link the OpenAPI document when relevant.

These tools have no authority to generate a metered label, access a workspace or deliver to a printer.
