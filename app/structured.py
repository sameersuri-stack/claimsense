import json
import re
import time


def _extract_json(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    text = text.replace("```json", "").replace("```", "")
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in model reply")
    return json.loads(text[start:end + 1])


def structured_call(llm, schema, prompt, tries=3):
    full = (
        prompt
        + "\n\nRespond with ONLY one JSON object that matches this JSON schema. "
        "No explanation, no markdown.\nSCHEMA:\n"
        + json.dumps(schema.model_json_schema())
    )
    last = None
    for i in range(tries):
        try:
            reply = llm.invoke(full)
            return schema.model_validate(_extract_json(reply.content))
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last