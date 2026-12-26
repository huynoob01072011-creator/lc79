import asyncio
import json
import os
import secrets
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from login import decode_session_key, extract_jwt_token, login_tele68, login_wlb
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
API_KEY_STORE: Dict[str, Dict[str, Any]] = {}


def json_utf8(data: Dict[str, Any], status_code: int = 200) -> Response:
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return Response(content=body, status_code=status_code, media_type="application/json; charset=utf-8")


def generate_api_key() -> str:
    return f"ztggh-apikey-{secrets.token_hex(16)}"


def build_vietnamese_info(entry: Dict[str, Any]) -> Dict[str, Any]:
    s = entry.get("decodedSession") or {}
    t = entry.get("tele68") or {}
    w = entry.get("wlbAuth") or {}
    v = entry.get("vippoint") or {}

    vip_level = v.get("level") if isinstance(v, dict) and v.get("level") is not None else t.get("curLevel", 0)
    vip_point = v.get("point") if isinstance(v, dict) and v.get("point") is not None else s.get("vippoint", 0)
    ranks = v.get("ranks") if isinstance(v, dict) and isinstance(v.get("ranks"), list) else []
    bonus_list = v.get("bonusAmount") if isinstance(v, dict) and isinstance(v.get("bonusAmount"), list) else []
    ratio_list = v.get("exchangeRatio") if isinstance(v, dict) and isinstance(v.get("exchangeRatio"), list) else []
    claimed_list = v.get("bonusClaimed") if isinstance(v, dict) and isinstance(v.get("bonusClaimed"), list) else []

    cur_threshold = ranks[vip_level - 1] if isinstance(vip_level, int) and 0 < vip_level <= len(ranks) else 0
    next_threshold = ranks[vip_level] if isinstance(vip_level, int) and 0 <= vip_level < len(ranks) else cur_threshold
    diem_con_thieu = round(max(0.0, float(next_threshold) - float(vip_point or 0)), 2) if next_threshold else 0.0

    jwt_tok = extract_jwt_token(w)
    at_tok = (
        (w.get("remoteLoginResp", {}) if isinstance(w, dict) else {}).get("accessToken")
        or t.get("accessToken")
        or s.get("accessToken")
        or ""
    )

    return {
        "thanh_cong": True,
        "apikey": entry.get("apiKey"),
        "ten_dang_nhap": entry.get("username"),
        "ten_nhan_vat": s.get("nickname") or entry.get("username"),
        "so_du_vin": s.get("vinTotal", 0),
        "cap_do_vip": vip_level,
        "diem_vip": round(float(vip_point or 0), 5),
        "diem_vip_tich_luy": s.get("vippointSave", 0),
        "diem_quy_doi": round(float(v.get("pointExchangeable", 0) or 0), 5) if isinstance(v, dict) else 0,
        "moc_vip_hien_tai": cur_threshold,
        "moc_vip_ke_tiep": next_threshold,
        "diem_can_len_vip": diem_con_thieu,
        "thuong_vip_hien_tai": bonus_list[vip_level - 1] if isinstance(vip_level, int) and 0 < vip_level <= len(bonus_list) else 0,
        "thuong_vip_ke_tiep": bonus_list[vip_level] if isinstance(vip_level, int) and 0 <= vip_level < len(bonus_list) else 0,
        "ty_le_quy_doi": ratio_list[vip_level - 1] if isinstance(vip_level, int) and 0 < vip_level <= len(ratio_list) else 0,
        "da_nhan_thuong_vip": claimed_list,
        "ngay_tao_tai_khoan": s.get("createTime") or "",
        "dia_chi_ip": s.get("ipAddress") or "",
        "so_dien_thoai": s.get("phoneNo") or "Chưa liên kết",
        "da_chung_thuc": bool(s.get("certificate", False)),
        "bao_mat_sdt": s.get("mobileSecure", 0),
        "bao_mat_app": s.get("appSecure", 0),
        "ma_dai_ly": s.get("daiLy", 0),
        "access_token": at_tok,
        "jwt_token": jwt_tok,
    }


async def execute_login_flow(
    username: str,
    password: str,
    is_md5: bool = False,
    cp: str = "R",
    cl: str = "R",
    pf: str = "ios",
    at: str = "",
) -> Dict[str, Any]:
    tele68_data = await login_tele68(
        username=username,
        password=password,
        is_md5=is_md5,
        cp=cp,
        cl=cl,
        pf=pf,
        at=at,
    )

    if not tele68_data or tele68_data.get("success") is not True or str(tele68_data.get("errorCode")) != "0":
        return {
            "success": False,
            "tele68": tele68_data,
            "wlbAuth": None,
            "vippoint": None,
        }

    session = decode_session_key(tele68_data.get("sessionKey", "")) or {}
    nick_name = session.get("nickname") or username
    at_token = (
        at.strip()
        or tele68_data.get("accessToken")
        or session.get("accessToken")
        or ""
    )

    wlb_auth = None
    vippoint_data = None
    try:
        wlb_auth = await login_wlb(
            nick_name=nick_name,
            session_key=tele68_data.get("sessionKey", ""),
            cp=cp,
            cl=cl,
            pf=pf,
            at=at_token,
        )
    except Exception:
        wlb_auth = None

    jwt_tok = extract_jwt_token(wlb_auth)
    if isinstance(wlb_auth, dict) and isinstance(wlb_auth.get("remoteLoginResp"), dict):
        at_token = wlb_auth["remoteLoginResp"].get("accessToken") or at_token

    if jwt_tok:
        try:
            vippoint_data = await fetch_vippoint(
                jwt_token=jwt_tok,
                access_token=at_token,
                cp=cp,
                cl=cl,
                pf=pf,
            )
        except Exception:
            vippoint_data = None

    api_key = generate_api_key()
    record = {
        "success": True,
        "apiKey": api_key,
        "username": username,
        "tele68": tele68_data,
        "decodedSession": session,
        "wlbAuth": wlb_auth,
        "vippoint": vippoint_data,
    }
    API_KEY_STORE[api_key] = record
    return record


async def _keep_alive_loop() -> None:
    ping_url = (os.environ.get("KEEP_ALIVE_URL") or "").strip()
    if not ping_url:
        return
    interval = int(os.environ.get("KEEP_ALIVE_SECONDS", "600"))
    while True:
        await asyncio.sleep(max(60, interval))
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                await client.get(ping_url)
        except Exception:
            pass


@app.on_event("startup")
async def on_startup() -> None:
    if (os.environ.get("KEEP_ALIVE_URL") or "").strip():
        asyncio.create_task(_keep_alive_loop())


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


@app.api_route("/", methods=["GET", "HEAD"])
async def serve_index():
    index_path = os.path.join(BASE_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_path)


@app.api_route("/health", methods=["GET", "HEAD"])
async def health_check():
    return Response(content="ok", status_code=200, media_type="text/plain")


@app.get("/api/login")
async def api_login_get(
    username: str = Query(..., description="Tên đăng nhập LC79"),
    password: Optional[str] = Query(None, description="Mật khẩu gốc (tự mã hóa MD5)"),
    pasword: Optional[str] = Query(None, description="Hỗ trợ tham số pasword"),
    cp: str = Query("R"),
    cl: str = Query("R"),
    pf: str = Query("ios"),
    at: str = Query(""),
):
    raw_pw = password if password is not None else pasword
    if not raw_pw:
        return json_utf8({"thanh_cong": False, "thong_bao": "Thiếu tham số password"}, status_code=400)
    try:
        res = await execute_login_flow(username=username, password=raw_pw, is_md5=False, cp=cp, cl=cl, pf=pf, at=at)
    except Exception as e:
        return json_utf8({"thanh_cong": False, "thong_bao": f"Lỗi kết nối tele68: {str(e)}"}, status_code=502)

    if not res.get("success"):
        msg = (res.get("tele68") or {}).get("message") or "Sai tài khoản hoặc mật khẩu"
        code = (res.get("tele68") or {}).get("errorCode", "unknown")
        return json_utf8({"thanh_cong": False, "thong_bao": msg, "ma_loi": code}, status_code=401)

    return json_utf8({
        "thanh_cong": True,
        "apikey": res["apiKey"],
        "ten_dang_nhap": username,
        "ten_nhan_vat": (res.get("decodedSession") or {}).get("nickname") or username,
        "thong_bao": "Đăng nhập thành công",
    })


@app.post("/api/login")
async def api_login_post(req: LoginRequest):
    try:
        res = await execute_login_flow(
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
    return res


@app.get("/api/infomation")
async def api_information(apikey: str = Query(..., description="API key dạng ztggh-apikey-...")):
    entry = API_KEY_STORE.get(apikey.strip())
    if not entry:
        return json_utf8({"thanh_cong": False, "thong_bao": "APIKEY không tồn tại hoặc đã hết hạn"}, status_code=404)
    return json_utf8(build_vietnamese_info(entry))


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
    port = int(os.environ.get("PORT", 10000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
