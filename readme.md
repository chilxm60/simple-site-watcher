# Simple Item Watcher (Playwright + AsyncIO)

A small learning project in Python that demonstrates how to:

- load a web page automatically using [Playwright](https://playwright.dev/python/)
- inspect the page content (HTML/DOM)
- poll the page regularly using `asyncio`
- send a notification (e.g. Discord webhook) when the availability status changes

## Features

- Async loop using `asyncio`
- Headless Chromium via Playwright
- Simple availability detection based on page text / button labels
- Optional Discord webhook on status change

## Configuration

At the top of the script (`simple_item_watcher.py`):

```python
PRODUCT_URL = "https://example.com/your-product"
PRODUCT_NAME = "Example Product"

DISCORD_WEBHOOK_URL = ""  # optional
