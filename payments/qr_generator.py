# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import urllib.parse

def generate_vietqr(bank_id, account_no, amount, memo, account_name="AUTO FORM BOT"):
    """
    Generates a VietQR link.
    API Format: https://img.vietqr.io/image/<BANK_ID>-<ACCOUNT_NO>-<TEMPLATE>.png?amount=<AMOUNT>&addInfo=<MEMO>&accountName=<NAME>
    """
    # Quick Link VietQR
    # Template: 'compact2' is a good visual style
    base_url = f"https://img.vietqr.io/image/{bank_id}-{account_no}-compact2.png"
    
    params = {
        "amount": amount,
        "addInfo": memo,
        "accountName": account_name
    }
    
    query_string = urllib.parse.urlencode(params)
    return f"{base_url}?{query_string}"
