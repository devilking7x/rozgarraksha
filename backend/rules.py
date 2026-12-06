"""RozgarRaksha rule engine.

Transparent, explainable checks for the classic fake-job patterns.
Runs on the raw posting text (and the optional URL) — no model needed.

Each rule returns a human-readable flag string when it fires, otherwise None.
"""

import re

# --- Fee keywords: the #1 scam signal in Indian fake job postings --------
FEE_KEYWORDS = [
    "registration fee",
    "registration fees",
    "training fee",
    "training fees",
    "security deposit",
    "refundable fee",
    "refundable deposit",
    "processing fee",
    "processing fees",
    "joining fee",
    "joining fees",
    "placement fee",
    "placement fees",
    "verification fee",
    "document verification fee",
    "pay rs",
    "pay ₹",
    "pay inr",
]

# --- Free-email domains: a real employer's HR rarely mails from these -----
FREE_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "yahoo.in",
    "hotmail.com",
    "outlook.com",
    "rediffmail.com",
    "mail.com",
    "protonmail.com",
    "gmx.com",
}

EMAIL_RE = re.compile(r"[\w.+-]+@([\w-]+\.[\w.-]+)", re.IGNORECASE)
PHONE_RE = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}")

# --- Contact-only channels: no company email / website, just chat apps ----
CHAT_ONLY_KEYWORDS = [
    "whatsapp only",
    "whatsapp me",
    "message on whatsapp",
    "dm on telegram",
    "telegram only",
    "contact on telegram",
    "ping me on whatsapp",
]

# --- Salary-outlier signal: "₹80,000/month for data entry, no experience" -
# Flagged only when a monthly figure is paired with a low-skill role word.
HIGH_SALARY_MONTHLY = 60000  # INR/month — suspicious for entry-level roles
LOW_SKILL_ROLE_WORDS = [
    "data entry",
    "form filling",
    "copy paste",
    "copy-paste",
    "captcha",
    "typing job",
    "work from home",
    "part time",
    "no experience",
    "fresher",
]

SALARY_RE = re.compile(
    r"(?:₹|rs\.?|inr)\s*([\d,]+)\s*(?:/|per)?\s*(?:month|monthly|/month)",
    re.IGNORECASE,
)


def check_fee_keywords(text: str) -> str | None:
    """Flag any fee / deposit demand in the posting."""
    lowered = text.lower()
    for keyword in FEE_KEYWORDS:
        if keyword in lowered:
            return f"Fee keyword found: '{keyword}'"
    return None


def check_free_email_hr(text: str) -> str | None:
    """Flag HR contact addresses on free-email domains."""
    for match in EMAIL_RE.finditer(text):
        domain = match.group(1).lower()
        if domain in FREE_EMAIL_DOMAINS:
            return f"HR contact uses free email: '{match.group(0)}'"
    return None


def check_chat_only_contact(text: str) -> str | None:
    """Flag postings that route contact only through WhatsApp/Telegram."""
    lowered = text.lower()
    has_company_email = any(
        m.group(1).lower() not in FREE_EMAIL_DOMAINS for m in EMAIL_RE.finditer(text)
    )
    has_website = bool(re.search(r"https?://\S+|www\.\S+", lowered))
    for keyword in CHAT_ONLY_KEYWORDS:
        if keyword in lowered and not has_company_email and not has_website:
            return f"Contact only via chat app: '{keyword}' (no company email/website)"
    return None


def check_salary_outlier(text: str) -> str | None:
    """Flag an implausibly high salary for a low-skill / fresher role."""
    lowered = text.lower()
    if not any(word in lowered for word in LOW_SKILL_ROLE_WORDS):
        return None
    for match in SALARY_RE.finditer(text):
        try:
            amount = int(match.group(1).replace(",", ""))
        except ValueError:
            continue
        if amount >= HIGH_SALARY_MONTHLY:
            return (
                f"Salary outlier: ₹{amount:,}/month for a low-skill/fresher role"
            )
    return None


ALL_CHECKS = [
    check_fee_keywords,
    check_free_email_hr,
    check_chat_only_contact,
    check_salary_outlier,
]


def run_rules(text: str) -> list[str]:
    """Run every rule over the posting text; return the list of flags fired."""
    if not text or not text.strip():
        return []
    flags: list[str] = []
    for check in ALL_CHECKS:
        flag = check(text)
        if flag:
            flags.append(flag)
    return flags
