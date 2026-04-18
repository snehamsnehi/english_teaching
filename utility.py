def parse_llm_output(text):
    parts = {"correction": "", "explanation": "", "reply": ""}
    
    try:
        sections = text.split("\n")
        for line in sections:
            if "Correction:" in line:
                parts["correction"] = line.replace("Correction:", "").strip()
            elif "Explanation:" in line:
                parts["explanation"] = line.replace("Explanation:", "").strip()
            elif "Reply:" in line:
                parts["reply"] = line.replace("Reply:", "").strip()
    except:
        parts["reply"] = text

    return parts