import json
from starlette.types import ASGIApp, Scope, Receive, Send

def clean_json_text(body_str: str) -> str:
    """
    Sanitizes unescaped control characters (newlines, tabs) within string values
    of a JSON-like string.
    """
    # Quick check: if it parses, don't touch it
    try:
        json.loads(body_str)
        return body_str
    except json.JSONDecodeError:
        pass

    # State machine to escape characters inside strings
    cleaned_chars = []
    in_string = False
    escape = False 

    for char in body_str:
        if in_string:
            if escape:
                cleaned_chars.append(char)
                escape = False
            else:
                if char == '\\':
                    cleaned_chars.append(char)
                    escape = True
                elif char == '"':
                    cleaned_chars.append(char)
                    in_string = False
                elif char == '\n':
                    cleaned_chars.append('\\n') # Escape literal newline
                elif char == '\t':
                    cleaned_chars.append('\\t') # Escape literal tab
                elif char == '\r':
                     cleaned_chars.append('\\r') # Escape literal carriage return
                elif ord(char) < 32:
                     pass # Skip other control chars
                else:
                    cleaned_chars.append(char)
        else:
            if char == '"':
                cleaned_chars.append(char)
                in_string = True
            else:
                cleaned_chars.append(char)
    
    return "".join(cleaned_chars)

class FixBadJsonMiddleware:
    """
    ASGI Middleware that intercepts POST requests to specific endpoints,
    reads the body, fixes unescaped control characters, and passes the 
    clean body to the application.
    """
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] == "http" and scope["method"] == "POST" and scope["path"] in ["/api/process", "/api/chat", "/api/summary"]:
            # Buffer the entire body
            body_bytes = b""
            more_body = True
            
            # Simple wrapper to read standard ASGI stream
            # We must consume the generator or loop
            # Note: We can't reuse 'receive' directly after reading.
            
            # Implementation note: We must read the stream ourselves here.
            try:
                while more_body:
                    message = await receive()
                    body_bytes += message.get("body", b"")
                    more_body = message.get("more_body", False)
            except Exception:
                # If read fails, just pass through (or error out)
                pass
            
            try:
                body_str = body_bytes.decode("utf-8")
                cleaned_str = clean_json_text(body_str)
                cleaned_bytes = cleaned_str.encode("utf-8")
            except Exception:
                # If decode fails, fallback to original
                cleaned_bytes = body_bytes

            # Create a new receive coroutine that returns the cleaned body
            # We return it in one chunk
            sent = False
            async def new_receive():
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": cleaned_bytes, "more_body": False}
                else:
                    # Return empty if called again (shouldn't happen with more_body=False but safe constraint)
                    return {"type": "http.request", "body": b"", "more_body": False}

            await self.app(scope, new_receive, send)
        else:
            # Pass through unchanged
            await self.app(scope, receive, send)

def normalize_text(text: str) -> str:
    if not text:
        return ""
    return text.strip()
