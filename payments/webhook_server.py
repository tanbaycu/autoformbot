# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from aiohttp import web

import logging
import database

# Configure your webhook security token if needed
WEBHOOK_SECRET = "MY_SUPER_SECRET_TOKEN" 

logger = logging.getLogger(__name__)

async def handle_webhook(request):
    """
    Handle incoming webhook from SePay/Casso/Casso-compatible service.
    Expected JSON payload varies, adapting to generic structure:
    {
        "content" (memo): "NAP 12345",
        "amount": 10000,
        "transferType": "in",
        ...
    }
    """
    try:
        data = await request.json()
        logger.info(f"Received Webhook Data: {data}")

        # Basic validation (adjust based on actual provider)
        # SePay Example: {"content": "NAP 12345", "transferAmount": 10000, ...}
        
        memo = data.get("content") or data.get("description") or ""
        amount = data.get("transferAmount") or data.get("amount") or 0
        
        # Parse User ID from Memo: "NAP <USER_ID>"
        user_id = None
        if "NAP" in memo.upper():
            parts = memo.upper().split()
            for p in parts:
                if p.isdigit() and len(p) > 5: # Telegram ID usually long
                    user_id = int(p)
                    break
        
        if user_id and amount > 0:
            # Conversion: 1,000 VND = 1 Xu
            xu_gained = amount / 1000
            
            logger.info(f"Processing Deposit: User {user_id} + {xu_gained} Xu ({amount} VND)")
            database.update_balance(user_id, xu_gained, f"Nạp tiền: {amount} VND")
            
            return web.json_response({"success": True, "message": "Balance updated"})
        else:
            return web.json_response({"success": False, "message": "Invalid data format or missing UserID"}, status=400)

    except Exception as e:
        logger.error(f"Webhook Error: {e}")
        return web.json_response({"success": False, "error": str(e)}, status=500)

async def start_server():
    app = web.Application()
    app.router.add_post('/webhook', handle_webhook)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', 8080) # Listen on port 8080
    await site.start()
    logger.info("Webhook Server started on port 8080")
