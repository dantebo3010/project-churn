# compressor.py
def compress(files: list[str]) -> str:
    result = []
    total_chars = 0
    MAX_CHARS = 50000  # Gemini context limit ke andar rakho

    for filepath in files:
        if total_chars >= MAX_CHARS:
            break
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            # comments aur blank lines hatao
            lines = [l for l in lines if l.strip() 
                    and not l.strip().startswith('#')
                    and not l.strip().startswith('//')
                    and not l.strip().startswith('*')]
            
            compressed = "".join(lines)
            result.append(f"\n--- {filepath} ---\n{compressed}")
            total_chars += len(compressed)
        except:
            pass
    
    return "\n".join(result)