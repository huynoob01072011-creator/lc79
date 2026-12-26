import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from login import decode_session_key, login_tele68, login_wlb
from vippoint import fetch_vippoint

app = FastAPI(title="ZTGGH LC79 Portal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class LoginRequest(BaseModel):
    username: str
    password: str
    is_md5: bool = False
    cp: str = "R"
    cl: str = "R"
    pf: str = "ios"
    at: str = ""


class VipPointRequest(BaseModel):
    jwt_token: str
    access_token: str = ""
    cp: str = "R"
    cl: str = "R"
    pf: str = "ios"


@app.get("/")
async def serve_index():
    index_path = os.path.join(BASE_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)


@app.post("/api/login")
async def api_login(req: LoginRequest):
    try:
        tele68_data = await login_tele68(
            username=req.username,
            password=req.password,
            is_md5=req.is_md5,
            cp=req.cp,
            cl=req.cl,
            pf=req.pf,
            at=req.at,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Lỗi kết nối tele68: {str(e)}")

    if not tele68_data or tele68_data.get("success") is not True or str(tele68_data.get("errorCode")) != "0":
        return {
            "success": False,
            "tele68": tele68_data,
            "wlbAuth": None,
            "vippoint": None,
        }

    session = decode_session_key(tele68_data.get("sessionKey", "")) or {}
    nick_name = session.get("nickname") or req.username

    wlb_auth = None
    vippoint_data = None
    try:
        wlb_auth = await login_wlb(
            nick_name=nick_name,
            session_key=tele68_data.get("sessionKey", ""),
            cp=req.cp,
            cl=req.cl,
            pf=req.pf,
            at=req.at,
        )
    except Exception:
        wlb_auth = None

    if wlb_auth and wlb_auth.get("token"):
        at_token = (
            wlb_auth.get("remoteLoginResp", {}).get("accessToken")
            or tele68_data.get("accessToken")
            or ""
        )
        try:
            vippoint_data = await fetch_vippoint(
                jwt_token=wlb_auth["token"],
                access_token=at_token,
                cp=req.cp,
                cl=req.cl,
                pf=req.pf,
            )
        except Exception:
            vippoint_data = None

    return {
        "success": True,
        "tele68": tele68_data,
        "decodedSession": session,
        "wlbAuth": wlb_auth,
        "vippoint": vippoint_data,
    }


@app.post("/api/vippoint")
async def api_vippoint(req: VipPointRequest):
    try:
        data = await fetch_vippoint(
            jwt_token=req.jwt_token,
            access_token=req.access_token,
            cp=req.cp,
            cl=req.cl,
            pf=req.pf,
        )
        if data is None:
            raise HTTPException(status_code=502, detail="Không lấy được dữ liệu vippoint")
        return {"success": True, "vippoint": data}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
