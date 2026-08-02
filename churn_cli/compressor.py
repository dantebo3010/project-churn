# compressor.py
import os

def compress(files: list[str]) -> str:
    result = []
    total_chars = 0

    # Provider ke hisaab se safe char budget:
    # - Groq free tier: TPM bahut tight (12k tokens/min) — sabse chhota rakha
    # - OpenAI: free trial/low-tier accounts ka bhi rate limit tight hota hai,
    #   paid accounts mein zyada khul jaata hai, but safe default rakha
    # - Gemini: free tier sabse generous hai
    provider = os.getenv("CHURN_PROVIDER", "").lower()
    if not provider:
        try:
            from . import config as cfgmod
            provider = cfgmod.get_active_provider()
        except Exception:
            provider = "gemini"

        MAX_CHARS_MAP = {
            "groq": 12000,
            "openai": 40000,   # 30000 → 40000, zyada endpoints cover karne ke liye
            "gemini": 60000,   # 50000 → 60000
        }
    MAX_CHARS = MAX_CHARS_MAP.get(provider, 20000)  # unknown provider ke liye safe fallback

    for filepath in files:
        if total_chars >= MAX_CHARS:
            break
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            lines = [l for l in lines if l.strip() 
                    and not l.strip().startswith('#')
                    and not l.strip().startswith('//')
                    and not l.strip().startswith('*')]
            
            compressed = "".join(lines)

            remaining = MAX_CHARS - total_chars
            if len(compressed) > remaining:
                compressed = compressed[:remaining]

            result.append(f"\n--- {filepath} ---\n{compressed}")
            total_chars += len(compressed)
        except:
            pass
    
    return "\n".join(result)