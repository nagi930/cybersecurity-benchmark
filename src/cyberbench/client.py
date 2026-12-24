"""Minimal OpenAI-compatible HTTP client using the standard library."""
import json
import os
import re
import time
from http.client import HTTPException
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

RETRYABLE={408,429,500,502,503,504}
CONTEXT=re.compile(r"context.{0,20}length|context_length_exceeded|maximum context|longer than the maximum model length",re.IGNORECASE)

class ClientError(RuntimeError):
    def __init__(self,message,context_exceeded=False):
        super().__init__(message)
        self.context_exceeded=context_exceeded

class Client:
    def __init__(self, base_url, api_key_env="VLLM_API_KEY", timeout=120, max_retries=0, backoff=1.0):
        self.base_url=base_url.rstrip("/")
        self.key=os.environ.get(api_key_env,"")
        self.timeout=timeout
        self.max_retries=max_retries
        self.backoff=backoff

    def request(self, path, payload=None):
        headers={"Accept":"application/json"}
        if self.key:
            headers["Authorization"]="Bearer "+self.key
        data=None
        if payload is not None:
            headers["Content-Type"]="application/json"
            data=json.dumps(payload).encode("utf-8")
        for attempt in range(self.max_retries+1):
            delay=min(self.backoff*2**attempt,60)
            try:
                with urlopen(Request(self.base_url+path,data=data,headers=headers),timeout=self.timeout) as response:
                    body=response.read()
                break
            except HTTPError as exc:
                try:
                    detail=exc.read(4000).decode("utf-8","replace")
                except (OSError,HTTPException):
                    detail=""
                finally:
                    exc.close()
                error=ClientError(f"HTTP {exc.code}",exc.code in (400,413,422) and bool(CONTEXT.search(detail)))
                if exc.code not in RETRYABLE:
                    raise error from None
                after=exc.headers.get("Retry-After","") if exc.headers else ""
                if after.isdigit():
                    delay=min(int(after),60)
            except (URLError,OSError,HTTPException) as exc:
                error=ClientError(type(exc).__name__)
            if attempt==self.max_retries:
                raise error from None
            time.sleep(delay)
        try:
            result=json.loads(body)
        except ValueError:
            raise ClientError("Invalid JSON response") from None
        if not isinstance(result,dict):
            raise ClientError("Unexpected response structure")
        return result

    def models(self):
        return self.request("/models")

    def complete(self, model, messages, temperature=0.0, max_tokens=4096, response_format=None):
        payload=dict(model=model,messages=messages,temperature=temperature,max_tokens=max_tokens)
        if response_format is not None:
            payload["response_format"]=response_format
        return self.request("/chat/completions",payload)

def client_from_config(config,default_key_env="VLLM_API_KEY"):
    return Client(config["base_url"],config.get("api_key_env",default_key_env),config.get("timeout",120),config.get("max_retries",2))
