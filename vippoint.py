from typing import Any, Dict, Optional
import httpx

API_WLB = "https://wlb.tele68.com"


async def fetch_vippoint(
    jwt_token: str,
    access_token: str,
    cp: str = "R",
    cl: str = "R",
    pf: str = "ios",
) -> Optional[Dict[str, Any]]:
    if not jwt_token:
        return None
    params = {
        "cp": cp.strip() or "R",
        "cl": cl.strip() or "R",
        "pf": pf.strip() or "ios",
        "at": access_token.strip(),
    }
    url = f"{API_WLB}/v1/lobby/vippoint"
    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "*/*",
    }
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        resp = await client.get(url, params=params, headers=headers)
        if resp.status_code == 200:
            return resp.json()
    return None
