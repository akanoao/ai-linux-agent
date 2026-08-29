"""External LLM query tool with privacy filtering (Gemini 2.5 Flash, google-genai SDK)."""
import os
import re
from typing import Optional
from google import genai  # ✅ Correct import


# ==============================================================
# 🔒 SANITIZATION LAYER
# ==============================================================
def sanitize_query(query: str) -> tuple[str, list[str]]:
    """Remove sensitive information from a query before sending to Gemini."""
    redacted_items = []
    sanitized = query

    patterns = {
        "IP Address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        "Email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "API Key/Token": r'\b[A-Za-z0-9_-]{20,}\b',
        "Password": r'(?i)(password|passwd|pwd)[\s:=]+[^\s]+',
        "Private Key": r'-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |DSA )?PRIVATE KEY-----',
        "Home Directory": r'/home/[a-zA-Z0-9_-]+',
        "Username in Path": r'/home/([a-zA-Z0-9_-]+)',
        "SSH Key": r'ssh-(?:rsa|ed25519|ecdsa) [A-Za-z0-9+/=]+',
    }

    for name, pattern in patterns.items():
        matches = re.findall(pattern, sanitized)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]
            redacted_items.append(f"{name}: {match}")
            sanitized = re.sub(
                re.escape(str(match)),
                f"[REDACTED_{name.upper().replace(' ', '_')}]",
                sanitized,
            )

    return sanitized, redacted_items


# ==============================================================
# ⚡ GEMINI 2.5 FLASH QUERY FUNCTION (google-genai)
# ==============================================================
def query_gemini(
    question: str,
    context: Optional[str] = None,
    sanitize: bool = True,
    model: str = "gemini-2.5-flash"
) -> str:
    """
    Query Google Gemini 2.5 Flash using the official google-genai SDK.
    """
    try:
        api_key = "AIzaSyD1pHIQ5TenLrw73uzImkgGcQWpetbLhX0"
        if not api_key:
            return (
                "❌ GEMINI_API_KEY not set.\n"
                "Run:\n   export GEMINI_API_KEY='your_api_key_here'\n"
                "Get one at https://aistudio.google.com/app/apikey"
            )

        # ✅ Use new-style client initialization
        client = genai.Client(api_key=api_key)

        # Sanitize query
        redacted_items = []
        if sanitize:
            question, q_redacted = sanitize_query(question)
            redacted_items.extend(q_redacted)
            if context:
                context, c_redacted = sanitize_query(context)
                redacted_items.extend(c_redacted)

        prompt = f"{context}\n\n{question}" if context else question

        # Generate response
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                temperature=0.7,
                top_p=0.95,
                top_k=40,
                max_output_tokens=2048,
            ),
        )

        # Extract text
        text = response.text.strip() if hasattr(response, "text") else str(response)

        # Format nicely
        output = "=" * 60 + "\nGemini 2.5 Flash Response\n" + "=" * 60 + "\n\n"
        output += text + "\n\n"

        if sanitize and redacted_items:
            output += "=" * 60 + "\nPrivacy Notice\n" + "=" * 60 + "\n"
            output += f"Sanitized {len(redacted_items)} item(s):\n"
            for item in redacted_items[:5]:
                output += f"  • {item}\n"
            if len(redacted_items) > 5:
                output += f"  ... and {len(redacted_items) - 5} more\n"

        return output

    except Exception as e:
        return f"❌ Error querying Gemini: {e}"


# ==============================================================
# 🧠 WRAPPER FUNCTION
# ==============================================================
def query_external_llm(
    question: str,
    task_type: str = "general",
    include_system_context: bool = False
) -> str:
    """
    Higher-level wrapper for formatted external LLM queries.
    """
    task_prompts = {
        "general": "Please help with: {question}",
        "coding": "As a coding assistant, help with: {question}\nProvide code examples.",
        "system_admin": "As a Linux admin, assist with: {question}",
        "troubleshooting": "Troubleshoot this issue: {question}\nProvide step-by-step diagnosis.",
        "explanation": "Explain in detail: {question}",
    }

    formatted_question = task_prompts.get(task_type, task_prompts["general"]).format(question=question)

    context = None
    if include_system_context:
        import platform
        import subprocess
        try:
            distro = subprocess.getoutput("lsb_release -d") or "Linux"
        except Exception:
            distro = "Linux"
        context = f"System: {distro}\nPython: {platform.python_version()}"

    return query_gemini(formatted_question, context=context, sanitize=True)


# ==============================================================
# 🔍 TEST CONNECTION
# ==============================================================
def test_gemini_connection() -> str:
    """
    Test connection to Gemini 2.5 Flash.
    """
    if not "AIzaSyD1pHIQ5TenLrw73uzImkgGcQWpetbLhX0":
        return (
            "❌ GEMINI_API_KEY not configured.\n"
            "Run:\n   export GEMINI_API_KEY='your_api_key_here'\n"
            "Get one from: https://aistudio.google.com/app/apikey"
        )

    result = query_gemini("Say 'Hello' if you can read this.", sanitize=False)
    if "Error" in result or "❌" in result:
        return f"❌ Connection test failed:\n{result}"
    return "✅ Gemini 2.5 Flash connection successful!"
