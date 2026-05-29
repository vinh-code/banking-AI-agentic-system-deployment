"""
Dummy policy data for banking intents.
Each entry: title, content (guidance), action (suggested next step).
"""

POLICIES: dict = {
    "lost_or_stolen_card": {
        "title": "Lost/Stolen Card Policy",
        "content": (
            "If your card is lost or stolen: 1) Immediately freeze your card via the mobile app "
            "or call our 24/7 hotline at 1800-XXX-XXXX. 2) Report to local police and obtain a report number. "
            "3) Request a replacement card through the app (arrives in 5-10 business days)."
        ),
        "action": "Freeze card → File police report → Request replacement card",
    },
    "compromised_card": {
        "title": "Compromised Card Policy",
        "content": (
            "If you suspect your card details have been compromised: 1) Block the card immediately via app. "
            "2) Review recent transactions and report any fraudulent ones. 3) Request a new card with a new number."
        ),
        "action": "Block card → Report fraud → Request new card",
    },
    "card_swallowed": {
        "title": "Card Retained by ATM",
        "content": (
            "If an ATM retains your card: 1) Note the ATM location and bank name. "
            "2) Contact the ATM owner bank to retrieve it. "
            "3) If not resolved within 3 business days, request a replacement via our app."
        ),
        "action": "Contact ATM bank → Request replacement if not returned in 3 days",
    },
    "pin_blocked": {
        "title": "PIN Blocked Policy",
        "content": (
            "Your PIN is blocked after 3 incorrect attempts. To unblock: "
            "1) Use the app to reset your PIN instantly. "
            "2) Alternatively, call our hotline for assisted reset. "
            "3) If you suspect unauthorized attempts, request a card freeze."
        ),
        "action": "Reset PIN via app → Freeze card if suspected fraud",
    },
    "terminate_account": {
        "title": "Account Termination Policy",
        "content": (
            "To close your account: 1) Ensure zero balance or transfer all funds out. "
            "2) Cancel all active direct debits and standing orders. "
            "3) Submit closure request via the app or in writing. Closure takes 5-7 business days."
        ),
        "action": "Zero balance → Cancel recurring payments → Submit closure request",
    },
    "card_arrival": {
        "title": "Card Delivery Information",
        "content": (
            "Standard card delivery: 5-10 business days. "
            "Express delivery (2-3 days) is available for a fee. "
            "Track your card in the app under 'Card Management'. "
            "If not arrived after 14 days, contact support."
        ),
        "action": "Track in app → Contact support if delayed > 14 days",
    },
    "card_delivery_estimate": {
        "title": "Card Delivery Estimate",
        "content": (
            "Delivery estimates: Standard 5-10 business days, Express 2-3 business days. "
            "Delays may occur due to postal issues or address verification."
        ),
        "action": "Check tracking in app → Contact support if overdue",
    },
    "activate_my_card": {
        "title": "Card Activation",
        "content": (
            "Activate your card via: 1) The mobile app (Cards → Activate). "
            "2) Making a chip-and-PIN purchase. "
            "3) Calling our automated activation line. "
            "Contactless is enabled after first PIN transaction."
        ),
        "action": "Activate via app or first PIN purchase",
    },
    "failed_transfer": {
        "title": "Failed Transfer Policy",
        "content": (
            "If a transfer has failed: 1) Check that recipient details (account/sort code) are correct. "
            "2) Ensure sufficient balance including any fees. "
            "3) Funds return to your account within 1-3 business days automatically."
        ),
        "action": "Verify recipient details → Retry → Wait 1-3 days for refund",
    },
    "declined_card_payment": {
        "title": "Declined Card Payment",
        "content": (
            "Card payments may be declined due to: insufficient funds, incorrect PIN, "
            "card not activated, or merchant restrictions. "
            "Check your balance and card status in the app."
        ),
        "action": "Check balance → Verify card status → Retry payment",
    },
    "declined_cash_withdrawal": {
        "title": "Declined Cash Withdrawal",
        "content": (
            "Cash withdrawal declines may be due to: daily limit exceeded, insufficient funds, "
            "ATM not supported, or card freeze. Daily ATM limit is £300."
        ),
        "action": "Check limits → Verify card status → Try a different ATM",
    },
    "transaction_charged_twice": {
        "title": "Duplicate Charge Policy",
        "content": (
            "If charged twice for the same transaction: 1) Wait 24-48 hours as one charge may be a pending authorisation. "
            "2) If both charges settle, raise a dispute via the app under 'Transactions → Dispute'. "
            "3) Refund processed within 5-10 business days."
        ),
        "action": "Wait 48hrs → Raise dispute via app → Refund in 5-10 days",
    },
    "Refund_not_showing_up": {
        "title": "Refund Not Showing",
        "content": (
            "Refunds can take 3-10 business days to appear. "
            "If after 10 days: 1) Check with the merchant. "
            "2) Raise a dispute via the app with proof of refund agreement."
        ),
        "action": "Wait 10 business days → Raise dispute with merchant proof",
    },
    "balance_not_updated_after_bank_transfer": {
        "title": "Balance Update Delay — Bank Transfer",
        "content": (
            "Incoming bank transfers typically reflect within 2 hours (Faster Payments). "
            "CHAPS and international transfers may take 1-2 business days. "
            "If delayed beyond expected time, contact support with the transfer reference."
        ),
        "action": "Wait per transfer type → Provide reference number to support",
    },
    "transfer_not_received_by_recipient": {
        "title": "Transfer Not Received",
        "content": (
            "If recipient hasn't received funds: 1) Verify the sort code and account number used. "
            "2) Check transfer status in the app. "
            "3) Allow up to 2 business days. "
            "4) If confirmed failed, contact support with transaction ID for a trace."
        ),
        "action": "Verify details → Check app → Contact support with transaction ID",
    },
    "change_pin": {
        "title": "PIN Change Policy",
        "content": (
            "Change your PIN: 1) Via the app under 'Cards → Change PIN'. "
            "2) At any supported ATM. "
            "New PIN takes effect immediately."
        ),
        "action": "Change via app or ATM",
    },
    "apple_pay_or_google_pay": {
        "title": "Apple Pay / Google Pay",
        "content": (
            "To add your card to Apple Pay or Google Pay: 1) Open Wallet app. "
            "2) Tap '+' and follow instructions. "
            "3) Verify via our app OTP. "
            "Supported on all Visa and Mastercard products."
        ),
        "action": "Add to Wallet → Verify via app OTP",
    },
    "top_up_failed": {
        "title": "Top-Up Failed",
        "content": (
            "Top-up failures may be due to: card limits, bank blocking, or incorrect details. "
            "Try a different funding source or contact your bank to allow the transaction."
        ),
        "action": "Check funding source → Contact issuing bank → Retry",
    },
    "request_refund": {
        "title": "Refund Request Process",
        "content": (
            "To request a refund: 1) First contact the merchant directly. "
            "2) If unsuccessful, raise a chargeback via app → Transactions → Dispute. "
            "3) Provide evidence (receipts, communications). Processing: 5-15 business days."
        ),
        "action": "Contact merchant → Raise dispute via app → Submit evidence",
    },
    "exchange_rate": {
        "title": "Exchange Rate Information",
        "content": (
            "We use the Mastercard/Visa interbank rate with no markup for most currencies. "
            "Weekend rates may be slightly different. "
            "Check live rates in the app before transacting."
        ),
        "action": "Check live rates in app before transacting",
    },
    "verify_my_identity": {
        "title": "Identity Verification",
        "content": (
            "Identity verification is required for compliance. "
            "Upload a valid government-issued photo ID and a selfie via the app. "
            "Verification typically completes within 24 hours."
        ),
        "action": "Upload ID + selfie via app → Wait up to 24 hours",
    },
    "passcode_forgotten": {
        "title": "Forgotten Passcode",
        "content": (
            "If you've forgotten your app passcode: 1) Tap 'Forgot Passcode' on the login screen. "
            "2) Verify identity via email/SMS OTP. "
            "3) Set a new passcode. Biometric login is also available."
        ),
        "action": "Use 'Forgot Passcode' → Verify via OTP → Set new passcode",
    },
}

DEFAULT_POLICY = {
    "title": "General Support",
    "content": (
        "For this inquiry, our support team will provide personalised assistance. "
        "Please use in-app chat for the fastest response, or call our 24/7 hotline."
    ),
    "action": "Contact support via app chat or call 24/7 hotline",
}
