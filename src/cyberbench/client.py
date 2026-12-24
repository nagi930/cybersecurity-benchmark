"""Minimal OpenAI-compatible HTTP client using the standard library."""
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

class ClientError(RuntimeError):
    pass

class Client:
    def __init__(self, base_url, api_key_env="VLLM_API_KEY", timeout=120):
        self.base_url=base_url.rstrip("/")
        self.key=os.environ.get(api_key_env,"")
        self.timeout=timeout

    def request(self, path, payload=None):
        headers={"Accept":"application/json"}
        if self.key:
            headers["Authorization"]="Bearer "+self.key
        data=None
        if payload is not None:
            headers["Content-Type"]="application/json"
            data=json.dumps(payload).encode("utf-8")
        req=Request(self.base_url+path,data=data,headers=headers)
        try:
            with urlopen(req,timeout=self.timeout) as response:
                result=json.load(response)
        except HTTPError as exc:
            raise ClientError(f"HTTP {exc.code}") from None
        except (URLError,TimeoutError,OSError,ValueError) as exc:
            raise ClientError(type(exc).__name__) from None
        if not isinstance(result,dict):
            raise ClientError("Unexpected response structure")
        return result

    def models(self):
        return self.request("/models")

    def complete(self, model, messages, temperature=0.0, max_tokens=4096):
        return self.request("/chat/completions",dict(model=model,messages=messages,temperature=temperature,max_tokens=max_tokens))
