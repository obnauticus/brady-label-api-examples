# From a manufacturing order to a barcode label PDF

A packing station needs a 3 × 2 inch label for part `ASM-1042`, revision `C`. The serial is `00018492`. The scanner must read all eight digits. This example shows how to check the input locally, submit one digital proof to the [Spoolstead Label API](https://spoolstead.com/developers) and recover it after a connection failure.

## Check a Brady label without a key

For Claude Code or Codex, [install the plugin](../README.md#install-the-plugin) or connect the [public MCP tools](https://spoolstead.com/integrations/mcp). Ask for the assembly sample and expected scan. Here are the tool names and arguments for that example. Use synthetic values only.

```json
[
  {"name":"lookup_brady_printer","arguments":{"model":"i7500"}},
  {"name":"get_sample_label","arguments":{"sample":"assembly"}},
  {"name":"prepare_brady_label_request","arguments":{"request_id":"wo-10482-00018492-label","part_number":"ASM-1042","serial_number":"00018492","revision":"C"}},
  {"name":"get_spoolstead_label_workflow","arguments":{}}
]
```

The [assembly PDF](https://spoolstead.com/media/assembly.pdf) contains one Code 128 barcode. Its expected value is `00018492`. The MCP tools return a draft with `submitted: false` and never generate a custom proof. Use the [marked web demo](https://spoolstead.com/demo) to try other fields. A demo scan starts with `DEMO-`.

## Prepare a CSV locally with Python

Use Python 3.9 or newer from the root of this repository. The sample CSV and the helper ship together. This command reads the CSV and produces draft requests locally. It works without an API key.

```sh
python3 skills/spoolstead-brady-labels/scripts/prepare.py skills/spoolstead-brady-labels/assets/work-orders.csv
```

For an ERP integration, record the generation ID and the exact JSON body together in durable storage before sending. The sample uses the manufacturing order, serial and intended operation to identify the generation. A spreadsheet that already removed leading zeros has lost information. Recover the original text from the source record.

```python
import json
import subprocess
import sys

drafts = json.loads(subprocess.check_output(
    [sys.executable, "skills/spoolstead-brady-labels/scripts/prepare.py"],
    text=True,
))
draft = drafts["requests"][0]
request_id = draft["headers"]["Idempotency-Key"]
body = draft["body"]
assert body["fields"]["serial_number"] == "00018492"
assert body["printer"] == "proof-bench"
```

If you use Odoo, map the product reference, serial or lot, and revision to the published layout. Keep a generation ID per intended label on the order. See the [Odoo manufacturing walkthrough](https://spoolstead.com/integrations/odoo). For an imported Brady Workstation layout, review the supported `.BWS` import in your workspace and publish the version before mapping its fields. The sample layout accepts up to 12 characters for a part, 16 for a serial and two for a revision.

## Request one digital proof from an approved workspace

Generation requires paid API access. Use the assigned HTTPS workspace origin with no path or trailing slash. The public site does not accept production requests. Use Python with `requests` on a trusted server. Never paste a key into an assistant or commit it to source control.

The function below expects the approved request ID and body from the previous example. It follows only the fixed workspace paths, accepts both immediate and asynchronous results, and checks the PDF against its receipt. It sends no print jobs. Calling it with a new ID can consume one generation credit.

```python
import hashlib
import re
import time

import requests


def proof_pdf(origin, api_key, request_id, body):
    if not re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::[0-9]+)?", origin):
        raise ValueError("Use the HTTPS origin assigned by the workspace operator")
    if body.get("printer") != "proof-bench":
        raise ValueError("This example only handles digital proofs")

    def call(method, path, **options):
        headers = {"Authorization": "Bearer " + api_key, **options.pop("headers", {})}
        response = requests.request(
            method, origin + path, headers=headers, allow_redirects=False,
            timeout=(5, 20), **options
        )
        if response.status_code not in ((200, 201, 202) if method == "POST" else (200,)):
            raise RuntimeError(f"Workspace returned HTTP {response.status_code}")
        return response

    response = call("POST", "/v1/labels", json=body, headers={
        "Idempotency-Key": request_id,
        "Prefer": "respond-async",
    })
    receipt = response.json()
    label_id = receipt["label_id"]
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}", label_id):
        raise ValueError("Invalid label ID")
    path = "/v1/labels/" + label_id
    for attempt in range(16):
        if receipt["label_id"] != label_id or any(
            receipt[k] != body[k] for k in ("template", "version", "printer")
        ):
            raise ValueError("Receipt mismatch")
        if receipt["expired"] or receipt["status"] == "failed":
            raise RuntimeError("Review the failed or expired proof")
        if receipt["status"] == "ready":
            pdf = call("GET", path + "/pdf")
            if not pdf.content.startswith(b"%PDF-") or not receipt["preview_hash"]:
                raise ValueError("Invalid proof")
            if pdf.headers["X-Preview-Hash"] != receipt["preview_hash"]:
                raise ValueError("Preview mismatch")
            if hashlib.sha256(pdf.content).hexdigest() != pdf.headers["X-Artifact-SHA256"]:
                raise ValueError("PDF checksum mismatch")
            return receipt, pdf.content
        if receipt["status"] not in ("queued", "rendering"):
            raise ValueError("Unexpected label state")
        if attempt == 15:
            break
        time.sleep(2)
        receipt = call("GET", path).json()
    raise TimeoutError("Resume with the saved request ID and unchanged body")
```

Once the operator approves a generation, supply the workspace values from your server's secret manager. For example, a process that receives these environment variables can save the result in a private directory. The exclusive create mode protects an existing copy on a retry.

```python
import os
from pathlib import Path

receipt, pdf = proof_pdf(
    os.environ["SPOOLSTEAD_URL"], os.environ["SPOOLSTEAD_API_KEY"], request_id, body
)
dest = Path(os.environ["SPOOLSTEAD_PROOF_DIRECTORY"]) / (receipt["label_id"] + ".pdf")
try:
    with dest.open("xb") as output:
        output.write(pdf)
except FileExistsError:
    if dest.is_symlink() or dest.read_bytes() != pdf:
        raise RuntimeError("Review the existing proof before continuing")
```

## Handle a retry at the station

| Event | Action |
| --- | --- |
| The POST timed out and no label ID was saved | Replay the exact saved request with the same key. A duplicate can return HTTP 200 and the existing ID. |
| HTTP 202 or a pending receipt | Poll `GET /v1/labels/{label_id}` until ready or failed. The POST response also gives a relative status URL in `Location` when queued. |
| HTTP 409 | Compare the key and payload with the original order. Resolve the conflict before creating a different generation. |
| HTTP 429 | Pause and check the workspace allowance or rate limit. |
| The ready PDF already exists | Reuse the file after checking the receipt and digest. Downloading an existing artifact does not require creating another generation. |

A saved PDF is a review step. Compare the part, revision, label dimensions and barcode with the order. Check [driver and stock requirements](https://spoolstead.com/compatibility) and verify one supervised scan on the target hardware before production. No part of this example dispatches to a physical printer.

[OpenAPI JSON](https://spoolstead.com/openapi.json) · [Full guide](https://spoolstead.com/guides/automate-brady-labels) · [API pilot](https://spoolstead.com/pilot?interest=api)
