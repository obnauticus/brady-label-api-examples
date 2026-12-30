# Spoolstead Work Orders

Check the path from a work order to a barcode label for a Brady printer. Use this plugin to review a sample before connecting a production system. It needs no account, API key or connected printer.

## Try one work order

> Check the Windows setup for a Brady i7500. Show me the Spoolstead assembly sample and tell me what the barcode scanner should read.

The fixed [assembly PDF](https://spoolstead.com/media/assembly.pdf) is 3 × 2 inches. The Code 128 barcode reads `00018492`. Matching the artwork to that value helps catch spreadsheet imports that dropped the leading zeros.

> Prepare a sample label request for part ASM-1042, revision C, serial 00018492 and request ID wo-10482-00018492-label. Show the draft without sending it.

> How do I use the Spoolstead REST API to retrieve the PDF if the first request timed out?

## What leaves your device

The plugin uses the [public Spoolstead connector](https://spoolstead.com/integrations/mcp). It sends only the selected tool and its arguments to Spoolstead. Use synthetic examples. Keep customer identifiers, production orders, files and credentials out of prompts. Spoolstead processes tool arguments in memory and discards them after the request. For rate limiting, it counts requests by a hash of the network address in one-minute windows. See the [privacy policy](https://spoolstead.com/privacy) and [terms](https://spoolstead.com/terms).

The connector is read-only. It cannot inspect a device, charge credits, sign into a workspace, create a custom PDF or queue a print. Actual generation requires separate, metered access. Test stock, driver and scan quality at your station before production.

## Help

If a tool is missing, check that the connector uses `https://spoolstead.com/tools/mcp` with no sign-in. A browser visit to the raw endpoint returns HTTP 405. Use the [interactive examples](https://spoolstead.com/integrations/mcp#try-tools) to check connectivity. If a serial number fails validation, keep it in quotes and check the template length.

[Work-order guide](https://spoolstead.com/guides/automate-brady-labels) · [API reference](https://spoolstead.com/developers) · [Support](https://spoolstead.com/support)

Spoolstead Software is independent of Brady.
