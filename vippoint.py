from typing import Any, Dict, Optional
import httpx

API_WLB = "https://wlb.tele68.com"
IOS_USER_AGENT = "Brothers/0 CFNetwork/3896.100.1.2.1 Darwin/27.0.0"


async def fetch_vippoint(
    jwt_token: str,
    access_token: str,
    cp: str = "R",
    cl: str = "R",
    pf: str = "ios",
) -> Optional[Dict[str, Any]]:
    token = (jwt_token or "").strip()
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    if not token:
        return None

    params = {
        "cp": (cp or "R").strip(),
        "cl": (cl or "R").strip(),
        "pf": (pf or "ios").strip(),
        "at": (access_token or "").strip(),
    }
    url = f"{API_WLB}/v1/lobby/vippoint"
    headers = {
        "Host": "wlb.tele68.com",
        "Content-Type": "application/json",
        "User-Agent": IOS_USER_AGENT,
        "Connection": "keep-alive",
        "Accept": "*/*",
        "Accept-Language": "vi-VN,vi;q=0.9",
        "Authorization": f"Bearer {token}",
        "Cache-Control": "no-cache",
    }
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.get(url, params=params, headers=headers)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, dict) and isinstance(data.get("data"), dict) and "point" not in data:
                return data["data"]
            return data
    return None
