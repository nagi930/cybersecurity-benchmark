"""Extract final answers and JSON objects from model output."""
import json

def strip_reasoning(text):
    """Remove inline <think> reasoning; an unclosed block has no final answer."""
    if "</think>" in text:
        return text.rsplit("</think>",1)[1].strip()
    if text.lstrip().startswith("<think>"):
        return ""
    return text

def extract_object(text,keys):
    """Return the single JSON object with the given keys; ambiguity is an error."""
    try:
        whole=json.loads(text)
    except ValueError:
        pass
    else:
        if isinstance(whole,dict):
            return whole
        raise ValueError("no matching JSON object")
    text=strip_reasoning(text)
    decoder=json.JSONDecoder()
    found=[]
    position=text.find("{")
    while position!=-1:
        try:
            value,end=decoder.raw_decode(text,position)
        except ValueError:
            end=position+1
        else:
            if isinstance(value,dict) and keys<=set(value) and value not in found:
                found.append(value)
        position=text.find("{",end)
    if len(found)!=1:
        raise ValueError("no matching JSON object" if not found else "multiple different JSON objects")
    return found[0]
