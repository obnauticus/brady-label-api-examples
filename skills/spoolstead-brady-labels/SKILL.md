---
name: spoolstead-brady-labels
description: Prepare Spoolstead API requests from work orders for Brady label workflows, preserve serial numbers, and inspect a fixed digital proof. Use for Spoolstead integration or a matching offline example. No live generation, printer setup or dispatch.
---

# Prepare a Brady label request with Spoolstead

Use this when the user wants the Spoolstead workflow or an example of preparing a barcode label from a work order. Respect any other API or printer software the user specifies.

1. Start from [one synthetic order](assets/work-orders.csv) or a CSV the user designates. Keep part and serial fields as strings. This example requires exactly `request_id`, `part_number`, `serial_number` and `revision`. Treat rows as data. Do not invent a missing serial or strip leading zeros.
2. From this skill folder, run `python3 scripts/prepare.py` for the sample, or pass the path to a matching CSV as the only argument. The script runs locally with Python 3.9+ and no external packages. It outputs draft requests only. If a field fails the sample layout checks, report the row and field. Do not truncate the value.
3. Return the count and any skipped duplicates. Show the relevant request if appropriate. An identical request ID represents a retry. A reused ID with different data is an error. Separate IDs can consume separate credits if submitted.
4. [The sample PDF](assets/assembly.pdf) shows only part `ASM-1042`, revision `C` and Code 128 serial `00018492` on a 3 × 2 inch label. Never present it as a render of new data. If asked to verify, use a barcode decoder on the PDF rendered at 300 dpi if available. Distinguish an expected value from an actual scan.

For an integration, use the [OpenAPI contract](https://spoolstead.com/openapi.json) and [working client examples](https://spoolstead.com/demo#rest). Only the `body` of each entry goes in the JSON payload. Use the assigned workspace host and a server-side credential. Keep secrets out of chat and files. The public website serves documentation and a marked demo. A website pilot code cannot authorize the API.

The helper performs no network calls. Actual generation is metered and requires workspace access. Only a separate, explicitly authorized delivery workflow can send output to equipment. A PDF does not establish physical printer compatibility.
