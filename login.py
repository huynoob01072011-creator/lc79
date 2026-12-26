import base64
import hashlib
import json
from typing import Any, Dict, Optional
import httpx

API_TELE68 = "https://apifo88daigia.tele68.com/api"
API_WLB = "https://wlb.tele68.com"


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
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.get(API_TELE68, params=params, headers={"Accept": "application/json, text/plain, */*"})
        resp.raise_for_status()
        data = resp.json()
    return data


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
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.post(
            url,
            params=params,
            json=payload,
            headers={"Content-Type": "application/json", "Accept": "*/*"},
        )
        if resp.status_code == 200:
            return resp.json()
    return None
