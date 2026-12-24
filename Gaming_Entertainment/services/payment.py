import re
import uuid


def create_transaction_id() -> str:
    return f"TXN-{uuid.uuid4().hex[:12].upper()}"


def verify_sandbox_card(card_number: str, expiry: str, cvv: str) -> tuple[bool, str]:
    digits = re.sub(r"\s+", "", card_number or "")
    if not digits.isdigit() or len(digits) != 16:
        return False, "Enter a valid 16-digit card number."
    if digits.startswith("0000"):
        return False, "Sandbox gateway declined this card."
    if not re.fullmatch(r"(0[1-9]|1[0-2])\/\d{2}", expiry or ""):
        return False, "Expiry must be in MM/YY format."
    if not re.fullmatch(r"\d{3,4}", cvv or ""):
        return False, "Enter a valid CVV."
    return True, "Payment authorized."
