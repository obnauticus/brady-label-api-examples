# Automate Brady barcode labels with Claude Code or Codex

Use Claude Code or Codex to turn a work order into a [Spoolstead Label API](https://spoolstead.com/developers) request. Spoolstead generates the label in your workspace. Your integration can download a PDF, PNG or SVG and stop for review before any physical delivery.

This example maps one CSV row to a 3 × 2 inch Code 128 label. Prepare requests locally with Python 3.9+ and inspect a [fixed sample PDF](skills/spoolstead-brady-labels/assets/assembly.pdf) without signing in. Custom API generation is metered and requires approved access. The [public demo](https://spoolstead.com/demo) generates marked proofs for sample values.

## Install the plugin

Choose the commands for your client. This adds the Spoolstead marketplace, the CSV skill and a public, read-only MCP connection. Review the [skill](skills/spoolstead-brady-labels/SKILL.md) and [server configuration](mcp.json) before installing. Start a fresh session after installation.

### Claude Code

```sh
claude plugin marketplace add obnauticus/brady-label-api-examples
claude plugin install spoolstead-brady-labels@spoolstead-software
```

### Codex

```sh
codex plugin marketplace add obnauticus/brady-label-api-examples
codex plugin add spoolstead-brady-labels@spoolstead-software
```

## Connect just the public MCP tools

Skip this step if you installed the plugin. The [MCP walkthrough](https://spoolstead.com/integrations/mcp) includes live examples. Use the command for your client.

```sh
claude mcp add --transport http spoolstead https://spoolstead.com/tools/mcp
```

```sh
codex mcp add spoolstead --url https://spoolstead.com/tools/mcp
```

Try “Check the Brady i7500 print path. Show me the Spoolstead assembly proof and the expected scan.” The public tools check a printer model, retrieve fixed sample links, validate a draft proof request or explain the REST workflow. They accept sample identifiers only, need no key and have no workspace or printer access. Use the local CSV script for private data. [Privacy](https://spoolstead.com/privacy) · [Support](https://spoolstead.com/support)

For the full example, see [Automate Brady labels with Claude Code or Codex](https://spoolstead.com/guides/automate-brady-labels).

## Run the example without credentials

From the root of this example run the command below. Python has no third-party dependencies here. You can substitute `py -3` on Windows.

```sh
python3 skills/spoolstead-brady-labels/scripts/prepare.py
```

The [example CSV](skills/spoolstead-brady-labels/assets/work-orders.csv) contains a part, a serial, a revision, and a unique ID for one label generation.

```csv
request_id,part_number,serial_number,revision
wo-10482-00018492-label,ASM-1042,00018492,C
```

The helper prepares the request locally and prints a JSON report. It never reads a key, sends a request, renders a label or contacts equipment. You can also supply a different file.

```sh
python3 skills/spoolstead-brady-labels/scripts/prepare.py path/to/work-orders.csv
```

Use UTF-8 CSV. Keep serial numbers as text so a spreadsheet preserves the zeros. For this example layout, part numbers allow up to 12 characters, serial numbers 16 and revisions 2. Use ASCII letters, digits, dots, underscores or hyphens. Other layouts can have different requirements. Give each intended generation its own unique request ID. The script collapses identical retries in a batch and rejects changed values under the same ID before emitting any requests.

## Ask a coding assistant

> Use the Spoolstead OpenAPI document at https://spoolstead.com/openapi.json to prepare a Brady barcode label request for part ASM-1042, serial “00018492”, revision C. Use product-identification version 1 and proof-bench. Show the JSON, preserve all eight serial digits and explain how to retry safely. Do not send the request or print anything.

For a project skill, inspect [the skill folder](skills/spoolstead-brady-labels/) and copy that folder into the relevant location in your project. Keep the folder name and bundled files together. The Python command also works without installing a skill.

| Client | Project location | Example |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/spoolstead-brady-labels/` | `/spoolstead-brady-labels Prepare the sample order.` |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/spoolstead-brady-labels/` | `Use $spoolstead-brady-labels to check this CSV for duplicates.` |

## Review the resulting REST request

The sample prepares one `POST /v1/labels`. Send each entry’s `body` as JSON with its own headers, adding the workspace credential on the server. The enclosing report only helps you inspect the batch.

```http
POST /v1/labels HTTP/1.1
Host: workspace.example
Authorization: Bearer <workspace-key>
Content-Type: application/json
Idempotency-Key: wo-10482-00018492-label

{
  "template": "product-identification",
  "version": 1,
  "printer": "proof-bench",
  "fields": {
    "part_number": "ASM-1042",
    "serial_number": "00018492",
    "revision": "C"
  }
}
```

`workspace.example` is a placeholder. With approved access, use your assigned workspace, a server-side secret and an HTTP client that sets Content-Length. Keep credentials out of chat. Confirm the published template and printer profile in the workspace before creating a label.

- Check the returned `status` for every response. A new ready label returns `201`. For `202`, poll the relative status URL in `Location` at your workspace until the label is ready or failed.
- Download `GET /v1/labels/{label_id}/pdf` when ready. The fixed sample scans as `00018492`. In the marked browser demo the barcode has a `DEMO-` prefix.
- After a timeout, retry with the same request ID and identical body. A duplicate can return `200` with the existing label. A key reused with changed data returns `409`. Review the intended change before issuing another key.
- Generating a proof creates no physical print job. Check your [Brady printer’s driver and stock requirements](https://spoolstead.com/compatibility) and verify one supervised label before production.

[API reference](https://spoolstead.com/developers) · [OpenAPI JSON](https://spoolstead.com/openapi.json) · [Client examples](https://spoolstead.com/demo#rest) · [Request API access](https://spoolstead.com/pilot?interest=api)

Spoolstead Software is independent of Brady. The helper contains no vendor software or rendering engine.
