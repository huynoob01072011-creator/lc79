import base64
import hashlib
import json
from typing import Any, Dict, Optional
import httpx

API_TELE68 = "https://apifo88daigia.tele68.com/api"
API_WLB = "https://wlb.tele68.com"
IOS_USER_AGENT = "Brothers/0 CFNetwork/3896.100.1.2.1 Darwin/27.0.0"


def md5_hash(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def decode_session_key(b64_str: str) -> Optional[Dict[str, Any]]:
    if not b64_str or not isinstance(b64_str, str):
        return None
    try:
        normalized = b64_str.strip().replace("-", "+").replace("_", "/")
        padding = len(normalized) % 4
        if padding:
            normalized += "=" * (4 - padding)
        raw_bytes = base64.b64decode(normalized)
        return json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        return None


def extract_jwt_token(payload: Optional[Dict[str, Any]]) -> str:
    if not isinstance(payload, dict):
        return ""
    for key in ("token", "jwtToken", "jwt", "access_token"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    data = payload.get("data")
    if isinstance(data, dict):
        for key in ("token", "jwtToken", "jwt"):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return ""


async def login_tele68(
    username: str,
    password: str,
    is_md5: bool = False,
    cp: str = "R",
    cl: str = "R",
    pf: str = "ios",
    at: str = "",
) -> Dict[str, Any]:
    encoded_pw = password.strip().lower() if is_md5 else md5_hash(password)
    params = {
        "c": "3",
        "un": username.strip(),
        "pw": encoded_pw,
        "cp": cp.strip() or "R",
        "cl": cl.strip() or "R",
        "pf": pf.strip() or "ios",
        "at": at.strip(),
    }
    headers = {
        "Accept": "*/*",
        "Accept-Language": "vi-VN,vi;q=0.9",
        "User-Agent": IOS_USER_AGENT,
        "Cache-Control": "no-cache",
    }
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.get(API_TELE68, params=params, headers=headers)
        resp.raise_for_status()
        return resp.json()


async def login_wlb(
    nick_name: str,
    session_key: str,
    cp: str = "R",
    cl: str = "R",
    pf: str = "ios",
    at: str = "",
) -> Optional[Dict[str, Any]]:
    params = {
        "cp": cp.strip() or "R",
        "cl": cl.strip() or "R",
        "pf": pf.strip() or "ios",
        "at": at.strip(),
    }
    url = f"{API_WLB}/v1/lobby/auth/login"
    payload = {
        "nickName": nick_name,
        "accessToken": session_key,
    }
    headers = {
        "Host": "wlb.tele68.com",
        "Content-Type": "application/json",
        "User-Agent": IOS_USER_AGENT,
        "Connection": "keep-alive",
        "Accept": "*/*",
        "Accept-Language": "vi-VN,vi;q=0.9",
        "Cache-Control": "no-cache",
    }
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.post(url, params=params, json=payload, headers=headers)
        if resp.status_code == 200:
            return resp.json()
    return None
