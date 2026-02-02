"""
Product Monitor
Main monitoring script - imports configuration from config.py
"""

import asyncio
import random
import sys
from datetime import datetime
from typing import Optional, Dict

import aiohttp
from playwright.async_api import async_playwright

# Import user configuration
try:
    from config import PRODUCTS, CHECK_INTERVAL, JITTER, DISCORD_WEBHOOK_URL, HEADLESS
except ImportError as e:
    print(f"❌ Configuration error: {e}")
    print("💡 Make sure config.py exists and has the required settings.")
    sys.exit(1)


# ==========================================
# LOGGING
# ==========================================

def log(message: str, product_name: str = None) -> None:
    """Simple logging with timestamp."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if product_name:
        print(f"[{now}] [{product_name}] {message}", flush=True)
    else:
        print(f"[{now}] {message}", flush=True)


# ==========================================
# BROWSER MANAGEMENT
# ==========================================

async def create_browser():
    """Create a browser instance."""
    playwright = await async_playwright().start()

    browser = await playwright.chromium.launch(
        headless=HEADLESS,
        args=["--disable-blink-features=AutomationControlled"]
    )

    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    )

    # Basic anti-detection
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
    """)

    page = await context.new_page()
    return playwright, browser, context, page


# ==========================================
# PRODUCT CHECKING
# ==========================================

async def check_product(page, product: Dict) -> Optional[bool]:
    """Check if a product is available."""
    try:
        log(f"Loading page...", product["name"])

        # Navigate to product page
        await page.goto(
            product["url"],
            wait_until="domcontentloaded",
            timeout=45000
        )

        # Wait for page to load
        await asyncio.sleep(3)

        # Get page content
        content = await page.content()
        lower_content = content.lower()

        # Check for out of stock indicators
        for text in product["stock_texts"]["out_of_stock"]:
            if text in lower_content:
                log(f"Out of stock: '{text}'", product["name"])
                return False

        # Check for available indicators
        for text in product["stock_texts"]["available"]:
            if text in lower_content:
                # Try to find a button with this text
                try:
                    button = page.locator(f"button:has-text('{text}')").first
                    if await button.count() > 0:
                        # Check if button is enabled
                        is_disabled = await button.get_attribute("disabled")
                        if not is_disabled:
                            log(f"Available: '{text}'", product["name"])
                            return True
                except:
                    # Text exists on page
                    log(f"Probably available: '{text}'", product["name"])
                    return True

        log("Status unclear", product["name"])
        return None

    except Exception as e:
        log(f"Error: {e}", product["name"])
        return None


# ==========================================
# NOTIFICATIONS
# ==========================================

async def send_discord_notification(product: Dict, is_available: bool):
    """Send Discord notification for status change."""
    if not DISCORD_WEBHOOK_URL:
        return

    try:
        if is_available:
            title = "🎉 Product Available"
            color = 0x00ff00  # Green
        else:
            title = "❌ Out of Stock"
            color = 0xff0000  # Red

        embed = {
            "title": title,
            "color": color,
            "fields": [
                {"name": "Product", "value": product["name"], "inline": True},
                {"name": "Status", "value": "Available" if is_available else "Out of Stock", "inline": True},
            ],
            "timestamp": datetime.now().isoformat(),
        }

        async with aiohttp.ClientSession() as session:
            await session.post(DISCORD_WEBHOOK_URL, json={"embeds": [embed]})
            log("Discord notification sent", product["name"])

    except Exception as e:
        log(f"Discord error: {e}", product["name"])


# ==========================================
# MAIN MONITORING LOOP
# ==========================================

async def monitor_products():
    """Main monitoring loop."""
    # Track status for each product
    product_status = {product["name"]: None for product in PRODUCTS}

    log("=" * 50)
    log("Product Monitor")
    log(f"Monitoring {len(PRODUCTS)} product(s)")
    log(f"Check interval: {CHECK_INTERVAL} seconds")
    log(f"Headless mode: {'On' if HEADLESS else 'Off'}")
    log("=" * 50)

    check_count = 0

    while True:
        check_count += 1
        log(f"\nCheck #{check_count}")

        for product in PRODUCTS:
            try:
                # Create fresh browser for this check
                playwright, browser, context, page = await create_browser()

                # Check product availability
                status = await check_product(page, product)

                # Clean up browser resources
                await context.close()
                await browser.close()
                await playwright.stop()

                # Get current status
                current_status = product_status[product["name"]]

                if status is not None:
                    if current_status is None:
                        # First check - log initial status
                        status_text = "Available" if status else "Out of stock"
                        log(f"Initial status: {status_text}", product["name"])
                        product_status[product["name"]] = status

                    elif status != current_status:
                        # Status changed - send notification
                        log("Status changed!", product["name"])
                        await send_discord_notification(product, status)
                        product_status[product["name"]] = status

                    else:
                        # Status unchanged
                        status_text = "Available" if status else "Out of stock"
                        log(f"Status unchanged: {status_text}", product["name"])

                else:
                    log("Could not determine status", product["name"])

                # Small delay between products
                await asyncio.sleep(2)

            except Exception as e:
                log(f"Error checking product: {e}", product["name"])
                await asyncio.sleep(5)

        # Calculate next check interval with random jitter
        interval = CHECK_INTERVAL + random.randint(-JITTER, JITTER)
        log(f"\nNext check in {interval} seconds...")
        await asyncio.sleep(interval)


# ==========================================
# ENTRY POINT
# ==========================================

async def main():
    """Main entry point."""
    print("\n" + "=" * 50)
    print("Product Monitor")
    print("=" * 50)
    print("A simple tool to monitor product availability.")
    print("")
    print("Configuration loaded from config.py")
    print(f"Products to monitor: {len(PRODUCTS)}")
    print(f"Check interval: {CHECK_INTERVAL} seconds")
    print("=" * 50)
    print("Press Ctrl+C to stop")
    print("=" * 50)
    print()

    try:
        await monitor_products()
    except KeyboardInterrupt:
        log("\nMonitor stopped by user")
    except Exception as e:
        log(f"\nUnexpected error: {e}")


if __name__ == "__main__":
    asyncio.run(main())