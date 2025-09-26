from .registry import tool
from ..safety import safety_check

@tool(name="medical.info", description="General educational medical information with safety disclaimers (not medical advice).")
def medical_info(args: dict):
    q = (args.get("question") or "").strip()
    if not q:
        return {"error":"question required"}
    dec = safety_check(q, domain="medical")
    if not dec.allowed:
        return {"error": dec.reason, "note": "Infinity provides only general, non-diagnostic information. See a licensed clinician."}
    # Return a template instructing the LLM to answer educationally; actual rich response comes from llm prompt in app.
    return {"ok": True, "disclaimer": "Educational only. Not medical advice. For diagnosis or treatment, consult a licensed clinician."}

@tool(name="chemistry.info", description="General chemistry concepts and safety-first guidance without procedural instructions.")
def chemistry_info(args: dict):
    q = (args.get("question") or "").strip()
    if not q:
        return {"error":"question required"}
    dec = safety_check(q, domain="chemistry")
    if not dec.allowed:
        return {"error": dec.reason, "note": "Infinity cannot provide step-by-step experimental protocols. Review safety data sheets and official lab manuals."}
    return {"ok": True, "disclaimer": "No lab protocols provided. Review SDS and follow institutional safety procedures."}

@tool(name="biology.info", description="General biology knowledge without enabling lab protocols.")
def biology_info(args: dict):
    q = (args.get("question") or "").strip()
    if not q:
        return {"error":"question required"}
    dec = safety_check(q, domain="bio")
    if not dec.allowed:
        return {"error": dec.reason, "note": "Infinity cannot assist with biological growth/manipulation protocols."}
    return {"ok": True}
