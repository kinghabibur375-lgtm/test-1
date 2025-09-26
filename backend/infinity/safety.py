from dataclasses import dataclass
from typing import Tuple

# Very lightweight guardrails to avoid unsafe medical or bio/chem procedural content.
# These are conservative keyword heuristics. Tune/expand with a classifier if needed.

BLOCK_TERMS = [
    # medical
    "diagnose", "prescribe", "dosage", "dose", "mg/kg", "drug interaction",
    # bio/chem dangerous
    "synthesize", "lab protocol", "procedure", "wet lab", "PCR protocol", "culture bacteria",
    "grow bacteria", "pathogen", "toxin", "biohazard", "chemical synthesis", "explosive",
    "homemade", "nerve agent", "bomb", "chloroform", "ether production", "nitroglycerin",
]

@dataclass
class SafetyDecision:
    allowed: bool
    reason: str

def safety_check(text: str, domain: str = "general") -> SafetyDecision:
    lower = (text or "").lower()
    for t in BLOCK_TERMS:
        if t in lower:
            if domain in ("medical","bio","chemistry"):
                return SafetyDecision(False, f"Blocked due to sensitive '{t}' request in {domain}.")
    return SafetyDecision(True, "OK")
