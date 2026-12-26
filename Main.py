import base64
import hashlib
import json
import secrets
import requests
from flask import Flask, Response, jsonify, request
from flask_cors import CORS

API_VERSION = '2.1'

LOGIN_URL = 'https://apifo88daigia.tele68.com/api'
AUTH_LOGIN_URL = 'https://wlb.tele68.com/v1/lobby/auth/login?cp=R&cl=R&pf=ios&at='
VIPPOINT_URL = 'https://wlb.tele68.com/v1/lobby/vippoint'
GIFTCODE_URL = 'https://gameapi.tele68.com/v1/giftcode/redemption'
LIST_BANK_URL = 'https://wlb.tele68.com/v1/lobby/payment-info/list-bank/cashout'
WALLET_USED_URL = 'https://gameapi.tele68.com/v1/payment-app/wallet-used'
CASHOUT_BANK_URL = 'https://gameapi.tele68.com/v1/payment-app/cash-out/bank'
CASHIN_BANK_URL = 'https://gameapi.tele68.com/v1/payment-app/cash-in/bank'

DEFAULT_RANKS = [0, 10, 50, 100, 500, 1000, 5000, 15000, 50000]

COMMON_HEADERS = {
    'User-Agent': 'Brothers/0 CFNetwork/3896.100.1.2.1 Darwin/27.0.0',
    'Accept': '*/*',
    'Accept-Language': 'vi-VN,vi;q=0.9',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Accept-Encoding': 'gzip, deflate',
}

JSON_HEADERS = {
    **COMMON_HEADERS,
    'Content-Type': 'application/json',
}

app = Flask(__name__)
CORS(app)

SESSION_STORE = {}

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, viewport-fit=cover">
<title>LC79 Portal</title>
<style>
:root {
    --bg: #f1f5f9;
    --card: #ffffff;
    --text: #0f172a;
    --muted: #64748b;
    --border: #e2e8f0;
    --primary: #2563eb;
    --primary-2: #1d4ed8;
    --primary-soft: #eff6ff;
    --success: #059669;
    --success-soft: #ecfdf5;
    --danger: #dc2626;
    --danger-soft: #fef2f2;
    --danger-border: #fecaca;
    --shadow: 0 4px 20px -6px rgba(15, 23, 42, 0.08), 0 1px 3px rgba(15, 23, 42, 0.04);
    --radius: 16px;
}
* { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
html, body {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: linear-gradient(180deg, #eff6ff 0%, var(--bg) 220px);
    color: var(--text);
    line-height: 1.5;
    min-height: 100dvh;
}
.mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
.hidden { display: none !important; }

header {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 30;
}
.header-inner {
    max-width: 640px;
    margin: 0 auto;
    padding: 12px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}
.brand-wrap { display: flex; align-items: center; gap: 10px; }
.logo {
    width: 34px; height: 34px;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #1e40af);
    color: #fff;
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 12px;
    box-shadow: 0 4px 12px -4px rgba(37, 99, 235, 0.55);
}
.brand { font-weight: 800; font-size: 15px; line-height: 1.1; }
.brand-sub { font-size: 11px; color: var(--muted); }
.header-right { display: flex; align-items: center; gap: 8px; }
.status-badge {
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11px; font-weight: 600;
    padding: 5px 10px;
    border-radius: 999px;
    background: #f8fafc;
    color: var(--muted);
    border: 1px solid var(--border);
}
.status-dot { width: 7px; height: 7px; border-radius: 999px; background: #94a3b8; }
.status-badge.online { background: var(--success-soft); color: var(--success); border-color: #a7f3d0; }
.status-badge.online .status-dot { background: var(--success); }

main {
    max-width: 640px;
    margin: 0 auto;
    padding: 16px 14px 92px;
}

.card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
    margin-bottom: 14px;
    box-shadow: var(--shadow);
}
.card-hero {
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 65%, #3b82f6 100%);
    color: #fff;
    border: none;
}
.card-hero .muted-hero { color: rgba(255,255,255,0.78); font-size: 12px; }
.card-hero .hero-balance { font-size: 30px; font-weight: 800; letter-spacing: -0.02em; margin: 4px 0 6px; }
.vip-pill {
    display: inline-flex; align-items: center;
    padding: 4px 10px; border-radius: 999px;
    background: rgba(255,255,255,0.2);
    border: 1px solid rgba(255,255,255,0.3);
    font-size: 11px; font-weight: 700;
}

.card h2 { font-size: 16px; font-weight: 700; margin-bottom: 2px; }
.sub { font-size: 12px; color: var(--muted); margin-bottom: 14px; }

.field { margin-bottom: 12px; }
.field label { display: block; font-size: 12px; font-weight: 600; margin-bottom: 5px; color: #334155; }
input, select {
    width: 100%;
    padding: 11px 12px;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    font-size: 15px;
    background: #fff;
    color: var(--text);
    transition: border-color .15s, box-shadow .15s;
}
input:focus, select:focus {
    outline: none;
    border-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
}
input[readonly] { background: #f1f5f9; color: #475569; }

.pw-wrap { position: relative; }
.pw-wrap input { padding-right: 54px; }
.pw-toggle {
    position: absolute; right: 8px; top: 50%; transform: translateY(-50%);
    border: none; background: transparent; color: var(--muted);
    font-size: 12px; font-weight: 600; cursor: pointer; padding: 4px 6px;
}

.btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    padding: 11px 16px;
    border-radius: 10px;
    border: 1px solid transparent;
    font-size: 14px; font-weight: 700;
    cursor: pointer;
    transition: transform .1s, background .15s, box-shadow .15s;
}
.btn:active { transform: scale(0.98); }
.btn:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
.btn-full { width: 100%; }
.btn-primary {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    color: #fff;
    box-shadow: 0 6px 16px -6px rgba(37, 99, 235, 0.65);
}
.btn-primary:hover { background: linear-gradient(135deg, #1d4ed8, #1e40af); }
.btn-outline { background: #fff; color: var(--text); border-color: var(--border); font-weight: 600; }
.btn-outline:hover { background: #f8fafc; border-color: #cbd5e1; }
.btn-soft { background: var(--primary-soft); color: var(--primary); font-weight: 600; }
.btn-danger { background: #fff; color: var(--danger); border-color: var(--danger-border); font-weight: 600; }
.btn-sm { padding: 5px 10px; font-size: 11px; border-radius: 8px; }

.alert {
    padding: 10px 12px;
    border-radius: 10px;
    font-size: 12px;
    margin-top: 12px;
    word-break: break-word;
    white-space: pre-wrap;
    overflow-x: auto;
}
.alert-error { background: var(--danger-soft); color: var(--danger); border: 1px solid var(--danger-border); }
.alert-success { background: var(--success-soft); color: var(--success); border: 1px solid #a7f3d0; }

.row-between { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }

.stat {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 10px 12px;
}
.stat-label { font-size: 11px; color: var(--muted); }
.stat-value { font-size: 17px; font-weight: 700; margin-top: 2px; }

.progress-track {
    width: 100%; height: 10px;
    background: #e2e8f0;
    border-radius: 999px;
    overflow: hidden;
    margin: 10px 0 8px;
}
.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #3b82f6, #1d4ed8);
    border-radius: 999px;
    width: 0%;
    transition: width .4s ease;
}

.token-box {
    background: #f8fafc;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 9px 11px;
    font-size: 11px;
    color: #334155;
    word-break: break-all;
    max-height: 68px;
    overflow-y: auto;
    margin-top: 5px;
}

.subtabs {
    display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
    background: #e2e8f0;
    padding: 4px;
    border-radius: 12px;
    margin-bottom: 14px;
}
.subtab-btn {
    border: none; background: transparent;
    padding: 9px; border-radius: 9px;
    font-size: 13px; font-weight: 700;
    color: #475569; cursor: pointer;
}
.subtab-btn.active { background: #fff; color: var(--primary); box-shadow: 0 2px 6px rgba(15,23,42,0.08); }

.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.chip {
    padding: 7px 13px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: #fff;
    color: #334155;
    font-size: 12px; font-weight: 700;
    cursor: pointer;
}
.chip.active { background: var(--primary); color: #fff; border-color: var(--primary); }

.qr-wrap {
    text-align: center;
    padding: 14px;
    border: 1px dashed #93c5fd;
    border-radius: 14px;
    margin: 12px 0;
    background: #f8fafc;
}
.qr-wrap img { max-width: 210px; height: auto; border-radius: 8px; }

.wallet-item {
    display: flex; align-items: center; justify-content: space-between;
    padding: 11px 12px;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: #fff;
    cursor: pointer;
    width: 100%;
    text-align: left;
    margin-bottom: 8px;
    transition: border-color .15s, background .15s;
}
.wallet-item:hover { background: var(--primary-soft); border-color: #93c5fd; }

.doc-item {
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 10px;
    background: #fff;
}
.method {
    font-size: 10px; font-weight: 700;
    padding: 2px 7px; border-radius: 6px;
    background: var(--primary-soft); color: var(--primary);
}

.hint {
    font-size: 11px; color: var(--muted);
    display: flex; align-items: center; gap: 5px;
    margin-top: 8px;
}

/* FIXED BOTTOM NAV */
.bottom-nav {
    position: fixed;
    left: 0; right: 0; bottom: 0;
    z-index: 40;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-top: 1px solid var(--border);
    padding-bottom: env(safe-area-inset-bottom, 0px);
    box-shadow: 0 -4px 20px -8px rgba(15, 23, 42, 0.12);
}
.bottom-nav-inner {
    max-width: 640px;
    margin: 0 auto;
    height: 64px;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    padding: 0 6px;
}
.nav-btn {
    border: none;
    background: transparent;
    color: var(--muted);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 3px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    transition: color .15s;
}
.nav-icon {
    width: 44px; height: 28px;
    border-radius: 999px;
    display: flex; align-items: center; justify-content: center;
    transition: background .18s, color .18s, transform .15s;
}
.nav-btn svg { width: 20px; height: 20px; }
.nav-btn.active { color: var(--primary); }
.nav-btn.active .nav-icon {
    background: var(--primary-soft);
    color: var(--primary);
    transform: translateY(-1px);
}

#toast {
    position: fixed;
    left: 50%;
    bottom: 80px;
    transform: translateX(-50%) translateY(8px);
    background: #0f172a;
    color: #fff;
    padding: 10px 16px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 500;
    z-index: 60;
    opacity: 0;
    pointer-events: none;
    transition: opacity .2s, transform .2s;
    max-width: 90vw;
    text-align: center;
    box-shadow: 0 10px 25px -8px rgba(15,23,42,0.45);
}
#toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
#toast.error { background: var(--danger); }
#toast.success { background: var(--success); }

@media (max-width: 460px) {
    .grid-2 { grid-template-columns: 1fr; }
}
</style>
</head>
<body>

<header>
    <div class="header-inner">
        <div class="brand-wrap">
            <div class="logo">LC79</div>
            <div>
                <div class="brand">LC79 Portal</div>
                <div class="brand-sub">API v2.1 · Tự động MD5</div>
            </div>
        </div>
        <div class="header-right">
            <span id="statusBadge" class="status-badge">
                <span class="status-dot"></span>
                <span id="statusText">Chưa đăng nhập</span>
            </span>
            <button id="logoutBtn" class="btn btn-sm btn-danger hidden">Thoát</button>
        </div>
    </div>
</header>

<main>
    <!-- TAB 1: HOME -->
    <section id="tab-home" class="tab-panel">
        <div id="loginCard" class="card" style="max-width:420px;margin:10px auto 0;">
            <h2>Đăng nhập</h2>
            <p class="sub">Mật khẩu sẽ tự động mã hoá MD5 trước khi gửi đi.</p>
            <form id="loginForm" autocomplete="off">
                <div class="field">
                    <label for="username">Tài khoản</label>
                    <input id="username" type="text" placeholder="Nhập tài khoản" required>
                </div>
                <div class="field">
                    <label for="password">Mật khẩu</label>
                    <div class="pw-wrap">
                        <input id="password" type="password" placeholder="Nhập mật khẩu hoặc mã MD5" required>
                        <button type="button" id="togglePwBtn" class="pw-toggle">Hiện</button>
                    </div>
                </div>
                <button id="loginBtn" type="submit" class="btn btn-primary btn-full">Đăng nhập</button>
            </form>
            <div class="hint">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
                <span>Hỗ trợ mã hoá MD5 phía trình duyệt và lưu phiên tự động.</span>
            </div>
            <div id="loginError" class="alert alert-error hidden"></div>
        </div>

        <div id="accountCard" class="hidden">
            <div class="card card-hero">
                <div class="row-between">
                    <div>
                        <div class="muted-hero">Xin chào</div>
                        <h2 id="accNickname" style="font-size:20px;color:#fff;margin:0;">---</h2>
                    </div>
                    <span id="vipBadge" class="vip-pill">VIP 1</span>
                </div>
                <div style="margin-top:16px;">
                    <div class="muted-hero">Số dư VIN</div>
                    <div id="vinBalance" class="hero-balance mono">0</div>
                    <div class="row-between">
                        <span class="muted-hero">Xu: <b id="xuBalance" class="mono" style="color:#fff;">0</b></span>
                        <button id="refreshVipBtn" class="btn btn-sm" style="background:rgba(255,255,255,0.2);color:#fff;border:1px solid rgba(255,255,255,0.28);">Làm mới</button>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="row-between">
                    <span style="font-size:14px;font-weight:700;">Tiến độ lên <span id="nextVipLabel">VIP 2</span></span>
                    <span id="progressPercentText" class="mono" style="font-size:14px;font-weight:800;color:var(--primary);">0%</span>
                </div>
                <div class="progress-track"><div id="vipProgressBar" class="progress-fill"></div></div>
                <div class="grid-2" style="margin-top:10px;">
                    <div class="stat">
                        <div class="stat-label">Điểm hiện tại</div>
                        <div id="vipTotalPoint" class="stat-value mono">0</div>
                    </div>
                    <div class="stat">
                        <div class="stat-label">Cần thêm</div>
                        <div id="pointsNeeded" class="stat-value mono">0</div>
                    </div>
                </div>
                <div class="row-between" style="margin-top:10px;font-size:12px;color:var(--muted);">
                    <span>Điểm đổi thưởng: <b id="pointExchangeable" class="mono" style="color:var(--text);">0</b></span>
                    <span>Mốc tới: <b id="vipNextTarget" class="mono" style="color:var(--text);">0</b></span>
                </div>
            </div>

            <div class="card">
                <div class="row-between" style="margin-bottom:10px;">
                    <h2 style="margin:0;">Tokens</h2>
                    <button id="copyAllTokensBtn" class="btn btn-sm btn-soft">Copy tất cả</button>
                </div>
                <div class="field">
                    <div class="row-between">
                        <label style="margin:0;">HDX Token</label>
                        <button class="btn btn-sm btn-outline" data-copy="hdxTokenBox">Copy</button>
                    </div>
                    <div id="hdxTokenBox" class="token-box mono">---</div>
                </div>
                <div class="field">
                    <div class="row-between">
                        <label style="margin:0;">Access Token</label>
                        <button class="btn btn-sm btn-outline" data-copy="accessTokenBox">Copy</button>
                    </div>
                    <div id="accessTokenBox" class="token-box mono">---</div>
                </div>
                <div class="field" style="margin-bottom:0;">
                    <div class="row-between">
                        <label style="margin:0;">JWT Token</label>
                        <button class="btn btn-sm btn-outline" data-copy="jwtTokenBox">Copy</button>
                    </div>
                    <div id="jwtTokenBox" class="token-box mono">---</div>
                </div>
            </div>
        </div>
    </section>

    <!-- TAB 2: WALLET -->
    <section id="tab-wallet" class="tab-panel hidden">
        <div class="subtabs">
            <button type="button" class="subtab-btn active" data-wtab="cashin">Nạp QR</button>
            <button type="button" class="subtab-btn" data-wtab="withdraw">Rút tiền</button>
        </div>

        <div id="wpanel-cashin" class="card">
            <div class="row-between" style="margin-bottom:12px;">
                <div>
                    <h2 style="margin:0;">Nạp tiền QR</h2>
                    <p class="sub" style="margin:0;">Tạo mã QR chuyển khoản tự động</p>
                </div>
                <span id="walletBalancePill" class="status-badge">0 VIN</span>
            </div>
            <div class="chips" id="cashinQuickAmounts">
                <button type="button" class="chip" data-amount="50000">50K</button>
                <button type="button" class="chip" data-amount="100000">100K</button>
                <button type="button" class="chip active" data-amount="200000">200K</button>
                <button type="button" class="chip" data-amount="500000">500K</button>
                <button type="button" class="chip" data-amount="1000000">1M</button>
            </div>
            <div class="field">
                <label for="cashinAmountInput">Số tiền nạp (VND)</label>
                <input id="cashinAmountInput" type="number" min="10000" step="10000" value="200000" class="mono">
            </div>
            <button id="cashinSubmitBtn" class="btn btn-primary btn-full">Tạo mã QR nạp tiền</button>

            <div id="cashinResultCard" class="hidden" style="margin-top:16px;">
                <div class="row-between" style="font-size:13px;">
                    <b>Thông tin chuyển khoản</b>
                    <span id="cashinCountdownBadge" class="mono status-badge">--:--</span>
                </div>
                <div class="qr-wrap"><img id="cashinQrImg" src="" alt="QR nạp tiền"></div>
                <div class="field">
                    <div class="row-between"><label style="margin:0;">Ngân hàng</label><button class="btn btn-sm btn-outline" data-copy="cashinBankText">Copy</button></div>
                    <div id="cashinBankText" class="token-box mono">---</div>
                </div>
                <div class="field">
                    <div class="row-between"><label style="margin:0;">Số tài khoản</label><button class="btn btn-sm btn-outline" data-copy="cashinAccountText">Copy</button></div>
                    <div id="cashinAccountText" class="token-box mono">---</div>
                </div>
                <div class="field">
                    <div class="row-between"><label style="margin:0;">Chủ tài khoản</label><button class="btn btn-sm btn-outline" data-copy="cashinNameText">Copy</button></div>
                    <div id="cashinNameText" class="token-box mono">---</div>
                </div>
                <div class="field">
                    <div class="row-between"><label style="margin:0;">Nội dung CK</label><button class="btn btn-sm btn-outline" data-copy="cashinMemoText">Copy</button></div>
                    <div id="cashinMemoText" class="token-box mono">---</div>
                </div>
                <div class="field">
                    <label>Số tiền</label>
                    <div id="cashinAmountText" class="token-box mono" style="font-weight:700;color:var(--success);">0 VND</div>
                </div>
                <div class="grid-2">
                    <button id="cashinOpenUrlBtn" type="button" class="btn btn-primary btn-full">Mở link QR</button>
                    <button id="cashinResetBtn" type="button" class="btn btn-outline btn-full">Tạo lại</button>
                </div>
            </div>
        </div>

        <div id="wpanel-withdraw" class="card hidden">
            <div class="row-between" style="margin-bottom:12px;">
                <div>
                    <h2 style="margin:0;">Rút tiền</h2>
                    <p class="sub" style="margin:0;">Chọn ví liên kết hoặc ngân hàng</p>
                </div>
                <button id="reloadBanksBtn" class="btn btn-sm btn-outline">Tải lại</button>
            </div>
            <div id="linkedWalletsBox" style="margin-bottom:12px;"></div>
            <div class="field">
                <label for="withdrawBankSelect">Ngân hàng</label>
                <select id="withdrawBankSelect"><option value="">-- Chọn ngân hàng --</option></select>
            </div>
            <div class="grid-2">
                <div class="field">
                    <label for="withdrawTypeInput">Mã NH (type)</label>
                    <input id="withdrawTypeInput" type="text" placeholder="MBB" readonly class="mono">
                </div>
                <div class="field">
                    <label for="withdrawNumberInput">Số tài khoản</label>
                    <input id="withdrawNumberInput" type="text" placeholder="Nhập số TK" class="mono">
                </div>
            </div>
            <div class="field">
                <label for="withdrawNameInput">Tên chủ tài khoản</label>
                <input id="withdrawNameInput" type="text" placeholder="NGUYEN VAN A" class="mono">
            </div>
            <div class="grid-2">
                <div class="field">
                    <label for="withdrawAmountInput">Số tiền rút (VND)</label>
                    <input id="withdrawAmountInput" type="number" min="1000" step="1000" placeholder="200000" class="mono">
                </div>
                <div class="field">
                    <label for="withdrawOtpInput">OTP (nếu có)</label>
                    <input id="withdrawOtpInput" type="text" class="mono">
                </div>
            </div>
            <button id="withdrawSubmitBtn" class="btn btn-primary btn-full">Xác nhận rút tiền</button>
        </div>
    </section>

    <!-- TAB 3: GIFTCODE -->
    <section id="tab-giftcode" class="tab-panel hidden">
        <div class="card">
            <h2>Nhập Giftcode LC79</h2>
            <p class="sub">Nhập mã chữ/số không dấu (ví dụ: PUNICMCOG).</p>
            <div class="field">
                <label for="giftcodeInput">Mã quà tặng</label>
                <input id="giftcodeInput" type="text" placeholder="PUNICMCOG" class="mono" style="text-transform:uppercase;text-align:center;font-weight:700;letter-spacing:0.08em;">
            </div>
            <button id="redeemCodeBtn" class="btn btn-primary btn-full">Nhập code ngay</button>
            <div id="giftcodeMsg" class="alert hidden"></div>
        </div>
    </section>

    <!-- TAB 4: API DOCS -->
    <section id="tab-docs" class="tab-panel hidden">
        <div class="card">
            <h2>Tài liệu API v2.1</h2>
            <p class="sub">Base URL: <code id="baseOriginCode" class="mono">---</code></p>
            <div id="docsList"></div>
        </div>
    </section>
</main>

<!-- FIXED BOTTOM NAV -->
<nav class="bottom-nav" aria-label="Điều hướng chính">
    <div class="bottom-nav-inner">
        <button type="button" class="nav-btn active" data-tab="home">
            <span class="nav-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            </span>
            <span>Tài khoản</span>
        </button>
        <button type="button" class="nav-btn" data-tab="wallet">
            <span class="nav-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>
            </span>
            <span>Nạp / Rút</span>
        </button>
        <button type="button" class="nav-btn" data-tab="giftcode">
            <span class="nav-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 12 20 22 4 22 4 12"/><rect x="2" y="7" width="20" height="5"/><line x1="12" y1="22" x2="12" y2="7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"/><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg>
            </span>
            <span>Giftcode</span>
        </button>
        <button type="button" class="nav-btn" data-tab="docs">
            <span class="nav-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
            </span>
            <span>API</span>
        </button>
    </div>
</nav>

<div id="toast"></div>

<script>
/* ---------------- MD5 (RFC 1321) ---------------- */
function md5(str) {
    function utf8(s) { return unescape(encodeURIComponent(s)); }
    function rotl(x, n) { return (x << n) | (x >>> (32 - n)); }
    function add(a, b) { return (a + b) | 0; }
    function cmn(q, a, b, x, s, t) { return add(rotl(add(add(a, q), add(x, t)), s), b); }
    function ff(a, b, c, d, x, s, t) { return cmn((b & c) | (~b & d), a, b, x, s, t); }
    function gg(a, b, c, d, x, s, t) { return cmn((b & d) | (c & ~d), a, b, x, s, t); }
    function hh(a, b, c, d, x, s, t) { return cmn(b ^ c ^ d, a, b, x, s, t); }
    function ii(a, b, c, d, x, s, t) { return cmn(c ^ (b | ~d), a, b, x, s, t); }
    function hex(n) {
        let s = '';
        for (let i = 0; i < 4; i++) s += ('0' + ((n >>> (i * 8)) & 255).toString(16)).slice(-2);
        return s;
    }
    const bytes = utf8(str);
    const n = bytes.length;
    const words = [];
    for (let i = 0; i < n; i++) words[i >> 2] |= bytes.charCodeAt(i) << ((i % 4) * 8);
    words[n >> 2] |= 0x80 << ((n % 4) * 8);
    words[(((n + 8) >> 6) << 4) + 14] = n * 8;
    let a = 1732584193, b = -271733879, c = -1732584194, d = 271733878;
    for (let i = 0; i < words.length; i += 16) {
        const oa = a, ob = b, oc = c, od = d;
        const w = idx => words[i + idx] | 0;
        a = ff(a,b,c,d,w(0),7,-680876936); d = ff(d,a,b,c,w(1),12,-389564586); c = ff(c,d,a,b,w(2),17,606105819); b = ff(b,c,d,a,w(3),22,-1044525330);
        a = ff(a,b,c,d,w(4),7,-176418897); d = ff(d,a,b,c,w(5),12,1200080426); c = ff(c,d,a,b,w(6),17,-1473231341); b = ff(b,c,d,a,w(7),22,-45705983);
        a = ff(a,b,c,d,w(8),7,1770035416); d = ff(d,a,b,c,w(9),12,-1958414417); c = ff(c,d,a,b,w(10),17,-42063); b = ff(b,c,d,a,w(11),22,-1990404162);
        a = ff(a,b,c,d,w(12),7,1804603682); d = ff(d,a,b,c,w(13),12,-40341101); c = ff(c,d,a,b,w(14),17,-1502002290); b = ff(b,c,d,a,w(15),22,1236535329);
        a = gg(a,b,c,d,w(1),5,-165796510); d = gg(d,a,b,c,w(6),9,-1069501632); c = gg(c,d,a,b,w(11),14,643717713); b = gg(b,c,d,a,w(0),20,-373897302);
        a = gg(a,b,c,d,w(5),5,-701558691); d = gg(d,a,b,c,w(10),9,38016083); c = gg(c,d,a,b,w(15),14,-660478335); b = gg(b,c,d,a,w(4),20,-405537848);
        a = gg(a,b,c,d,w(9),5,568446438); d = gg(d,a,b,c,w(14),9,-1019803690); c = gg(c,d,a,b,w(3),14,-187363961); b = gg(b,c,d,a,w(8),20,1163531501);
        a = gg(a,b,c,d,w(13),5,-1444681467); d = gg(d,a,b,c,w(2),9,-51403784); c = gg(c,d,a,b,w(7),14,1735328473); b = gg(b,c,d,a,w(12),20,-1926607734);
        a = hh(a,b,c,d,w(5),4,-378558); d = hh(d,a,b,c,w(8),11,-2022574463); c = hh(c,d,a,b,w(11),16,1839030562); b = hh(b,c,d,a,w(14),23,-35309556);
        a = hh(a,b,c,d,w(1),4,-1530992060); d = hh(d,a,b,c,w(4),11,1272893353); c = hh(c,d,a,b,w(7),16,-155497632); b = hh(b,c,d,a,w(10),23,-1094730640);
        a = hh(a,b,c,d,w(13),4,681279174); d = hh(d,a,b,c,w(0),11,-358537222); c = hh(c,d,a,b,w(3),16,-722521979); b = hh(b,c,d,a,w(6),23,76029189);
        a = hh(a,b,c,d,w(9),4,-640364487); d = hh(d,a,b,c,w(12),11,-421815835); c = hh(c,d,a,b,w(15),16,530742520); b = hh(b,c,d,a,w(2),23,-995338651);
        a = ii(a,b,c,d,w(0),6,-198630844); d = ii(d,a,b,c,w(7),10,1126891415); c = ii(c,d,a,b,w(14),15,-1416354905); b = ii(b,c,d,a,w(5),21,-57434055);
        a = ii(a,b,c,d,w(12),6,1700485571); d = ii(d,a,b,c,w(3),10,-1894986606); c = ii(c,d,a,b,w(10),15,-1051523); b = ii(b,c,d,a,w(1),21,-2054922799);
        a = ii(a,b,c,d,w(8),6,1873313359); d = ii(d,a,b,c,w(15),10,-30611744); c = ii(c,d,a,b,w(6),15,-1560198380); b = ii(b,c,d,a,w(13),21,1309151649);
        a = ii(a,b,c,d,w(4),6,-145523070); d = ii(d,a,b,c,w(11),10,-1120210379); c = ii(c,d,a,b,w(2),15,718787259); b = ii(b,c,d,a,w(9),21,-343485551);
        a = add(a, oa); b = add(b, ob); c = add(c, oc); d = add(d, od);
    }
    return hex(a) + hex(b) + hex(c) + hex(d);
}
function ensureMd5(pw) {
    const t = (pw || '').trim();
    return /^[0-9a-fA-F]{32}$/.test(t) ? t.toLowerCase() : md5(t);
}

/* ---------------- STATE & HELPERS ---------------- */
const S = { hdxToken: null, account: null, vip: null, tokens: null, cashinCountdown: null };
const LS_KEY = 'hdx_session_v2';

const $ = id => document.getElementById(id);
const show = id => $(id)?.classList.remove('hidden');
const hide = id => $(id)?.classList.add('hidden');
const txt = (id, v) => { const el = $(id); if (el) el.textContent = v; };
const fmtNum = n => (n == null || isNaN(Number(n))) ? '0' : Number(n).toLocaleString('vi-VN');

function toast(msg, type = '') {
    const el = $('toast');
    el.textContent = msg;
    el.className = 'show ' + type;
    clearTimeout(toast._t);
    toast._t = setTimeout(() => { el.className = ''; }, 2400);
}

async function copyText(text) {
    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
            return true;
        }
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed'; ta.style.left = '-9999px';
        document.body.appendChild(ta); ta.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(ta);
        return ok;
    } catch { return false; }
}

async function api(path, { method = 'GET', params = {}, body = null } = {}) {
    const url = new URL(path, window.location.origin);
    if (S.hdxToken && !params.token) params.token = S.hdxToken;
    Object.entries(params).forEach(([k, v]) => {
        if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, String(v));
    });
    const opts = { method, headers: { 'Content-Type': 'application/json' } };
    if (body) opts.body = JSON.stringify(body);
    const res = await fetch(url.toString(), opts);
    let data = null;
    try { data = await res.json(); } catch {}
    return { ok: res.ok, status: res.status, data };
}

/* ---------------- NAVIGATION ---------------- */
function showTab(name) {
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
    show('tab-' + name);
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === name));
    if (name === 'wallet' && S.hdxToken) loadBanksAndWallets();
    if (name === 'docs') updateDocUrls();
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
document.querySelectorAll('.nav-btn').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));

document.querySelectorAll('.subtab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.subtab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const target = btn.dataset.wtab;
        if (target === 'cashin') { show('wpanel-cashin'); hide('wpanel-withdraw'); }
        else { hide('wpanel-cashin'); show('wpanel-withdraw'); if (S.hdxToken) loadBanksAndWallets(); }
    });
});

document.addEventListener('click', async e => {
    const btn = e.target.closest('[data-copy]');
    if (!btn) return;
    const src = $(btn.dataset.copy);
    if (src && await copyText(src.textContent.trim())) toast('Đã copy', 'success');
});

$('copyAllTokensBtn').addEventListener('click', async () => {
    const text = ['hdxTokenBox', 'accessTokenBox', 'jwtTokenBox'].map(id => $(id).textContent.trim()).join('\n');
    if (await copyText(text)) toast('Đã copy tất cả tokens', 'success');
});

$('togglePwBtn').addEventListener('click', () => {
    const input = $('password');
    const isPw = input.type === 'password';
    input.type = isPw ? 'text' : 'password';
    $('togglePwBtn').textContent = isPw ? 'Ẩn' : 'Hiện';
});

/* ---------------- ACCOUNT & VIP ---------------- */
function renderAccount() {
    const badge = $('statusBadge');
    if (!S.account) {
        hide('accountCard'); show('loginCard'); hide('logoutBtn');
        badge.className = 'status-badge';
        txt('statusText', 'Chưa đăng nhập');
        txt('walletBalancePill', '0 VIN');
        return;
    }
    show('accountCard'); hide('loginCard'); show('logoutBtn');
    badge.className = 'status-badge online';
    txt('statusText', S.account.nickname || 'Active');
    txt('accNickname', S.account.nickname || '---');
    txt('vinBalance', fmtNum(S.account.vinTotal));
    txt('xuBalance', fmtNum(S.account.xuTotal));
    txt('walletBalancePill', fmtNum(S.account.vinTotal) + ' VIN');
    txt('hdxTokenBox', S.hdxToken || '---');
    txt('accessTokenBox', S.tokens?.accessToken || '---');
    txt('jwtTokenBox', S.tokens?.jwtToken || '---');
}

function renderVip() {
    if (!S.vip) return;
    const v = S.vip;
    txt('vipBadge', 'VIP ' + (v.level || 1));
    txt('nextVipLabel', 'VIP ' + (v.nextLevel || 1));
    txt('progressPercentText', (v.progressPercent || 0).toFixed(1) + '%');
    txt('vipTotalPoint', fmtNum(v.point));
    txt('pointsNeeded', fmtNum(v.pointsNeeded));
    txt('pointExchangeable', fmtNum(v.pointExchangeable));
    txt('vipNextTarget', fmtNum(v.nextTarget));
    $('vipProgressBar').style.width = Math.min(100, Math.max(0, v.progressPercent || 0)) + '%';
}

function showLoginError(msg, detail = '') {
    const el = $('loginError');
    const detailText = detail
        ? (typeof detail === 'string' ? detail : JSON.stringify(detail, null, 2))
        : '';
    el.textContent = detailText ? `${msg}\nChi tiết:\n${detailText}` : msg;
    show('loginError');
}

$('loginForm').addEventListener('submit', async e => {
    e.preventDefault();
    hide('loginError');
    const username = $('username').value.trim();
    const rawPw = $('password').value.trim();
    if (!username || !rawPw) { showLoginError('Nhập đầy đủ tài khoản và mật khẩu.'); return; }
    const pwMd5 = ensureMd5(rawPw);

    $('loginBtn').disabled = true;
    $('loginBtn').textContent = 'Đang đăng nhập...';
    try {
        // Send both username/password and un/pw with MD5 password for compatibility
        const r = await api('/api/login', {
            method: 'POST',
            body: { username, password: pwMd5, un: username, pw: pwMd5 },
        });
        if (!r.ok || !r.data?.success) {
            showLoginError(r.data?.message || `Đăng nhập thất bại (HTTP ${r.status})`, r.data?.detail || '');
            return;
        }
        S.hdxToken = r.data.hdxToken;
        S.account = r.data.account;
        S.vip = r.data.vip;
        S.tokens = r.data.tokens;
        localStorage.setItem(LS_KEY, JSON.stringify({
            hdxToken: S.hdxToken,
            accessToken: S.tokens.accessToken,
            jwtToken: S.tokens.jwtToken,
            nickname: S.account.nickname,
            account: S.account,
        }));
        renderAccount();
        renderVip();
        updateDocUrls();
        toast('Đăng nhập thành công', 'success');
    } catch (err) {
        showLoginError('Lỗi kết nối tới server.', err.message);
    } finally {
        $('loginBtn').disabled = false;
        $('loginBtn').textContent = 'Đăng nhập';
    }
});

async function restoreSession() {
    const raw = localStorage.getItem(LS_KEY);
    if (!raw) return;
    try {
        const saved = JSON.parse(raw);
        if (!saved.accessToken || !saved.jwtToken || !saved.nickname) return;
        const r = await api('/api/restore', {
            method: 'POST',
            body: {
                accessToken: saved.accessToken,
                jwtToken: saved.jwtToken,
                nickname: saved.nickname,
                account: saved.account || {},
            },
        });
        if (r.ok && r.data?.success) {
            S.hdxToken = r.data.hdxToken;
            S.account = r.data.account;
            S.vip = r.data.vip;
            S.tokens = r.data.tokens;
            renderAccount();
            renderVip();
            updateDocUrls();
        }
    } catch {}
}

$('logoutBtn').addEventListener('click', () => {
    localStorage.removeItem(LS_KEY);
    S.hdxToken = S.account = S.vip = S.tokens = null;
    stopCashinCountdown();
    renderAccount();
    updateDocUrls();
    showTab('home');
});

$('refreshVipBtn').addEventListener('click', async () => {
    if (!S.hdxToken) return toast('Vui lòng đăng nhập', 'error');
    try {
        const r = await api('/api/huydaixuvn/lc79/me');
        if (r.ok && r.data?.success) {
            S.vip = r.data.vip;
            S.account = r.data.account;
            renderAccount();
            renderVip();
            toast('Đã cập nhật VIP', 'success');
        } else {
            toast(r.data?.loi || 'Không cập nhật được VIP', 'error');
        }
    } catch (e) { toast('Lỗi kết nối: ' + e.message, 'error'); }
});

/* ---------------- CASH-IN ---------------- */
document.querySelectorAll('#cashinQuickAmounts .chip').forEach(chip => {
    chip.addEventListener('click', () => {
        document.querySelectorAll('#cashinQuickAmounts .chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        $('cashinAmountInput').value = chip.dataset.amount;
    });
});

function stopCashinCountdown() {
    if (S.cashinCountdown) { clearInterval(S.cashinCountdown); S.cashinCountdown = null; }
}
function startCashinCountdown(expireUnix) {
    stopCashinCountdown();
    const end = (expireUnix && expireUnix > 1e9) ? expireUnix * 1000 : Date.now() + 900000;
    const tick = () => {
        const left = Math.max(0, Math.floor((end - Date.now()) / 1000));
        const mm = String(Math.floor(left / 60)).padStart(2, '0');
        const ss = String(left % 60).padStart(2, '0');
        txt('cashinCountdownBadge', left <= 0 ? 'HẾT HẠN' : `${mm}:${ss}`);
        if (left <= 0) stopCashinCountdown();
    };
    tick();
    S.cashinCountdown = setInterval(tick, 1000);
}

$('cashinSubmitBtn').addEventListener('click', async () => {
    if (!S.hdxToken) return toast('Vui lòng đăng nhập', 'error');
    const amount = parseInt($('cashinAmountInput').value || '0', 10);
    if (!amount || amount <= 0) return toast('Số tiền không hợp lệ', 'error');
    $('cashinSubmitBtn').disabled = true;
    $('cashinSubmitBtn').textContent = 'Đang tạo QR...';
    try {
        const r = await api('/api/huydaixuvn/lc79/cashin', { params: { amount } });
        if (r.ok && r.data?.trang_thai) {
            const d = r.data;
            $('cashinQrImg').src = d.qr_image_url || '';
            txt('cashinBankText', d.ngan_hang || '---');
            txt('cashinAccountText', d.so_tai_khoan || '---');
            txt('cashinNameText', d.ten_tai_khoan || '---');
            txt('cashinMemoText', d.noi_dung || '---');
            txt('cashinAmountText', fmtNum(d.so_tien || amount) + ' VND');
            show('cashinResultCard');
            startCashinCountdown(d.het_han || 0);
            $('cashinOpenUrlBtn').onclick = () => {
                const url = d.url || d.qr_link || '';
                if (url) window.open(url, '_blank');
                else toast('Không có link QR', 'error');
            };
            toast('Tạo mã QR thành công', 'success');
        } else {
            toast(r.data?.thong_bao || r.data?.loi || 'Tạo QR thất bại', 'error');
        }
    } catch (e) { toast('Lỗi kết nối: ' + e.message, 'error'); }
    finally {
        $('cashinSubmitBtn').disabled = false;
        $('cashinSubmitBtn').textContent = 'Tạo mã QR nạp tiền';
    }
});
$('cashinResetBtn').addEventListener('click', () => { hide('cashinResultCard'); stopCashinCountdown(); });

/* ---------------- WITHDRAW ---------------- */
$('reloadBanksBtn').addEventListener('click', loadBanksAndWallets);
async function loadBanksAndWallets() {
    if (!S.hdxToken) return toast('Vui lòng đăng nhập', 'error');
    try {
        const rb = await api('/api/huydaixuvn/lc79/banks');
        if (rb.ok && rb.data?.trang_thai) {
            const sel = $('withdrawBankSelect');
            sel.innerHTML = '<option value="">-- Chọn ngân hàng --</option>';
            (rb.data.ngan_hang || []).forEach(b => {
                const code = b.code || b.type || b.bankCode || b.id || '';
                const name = b.name || b.bankName || b.title || code;
                const opt = document.createElement('option');
                opt.value = code;
                opt.textContent = `${name} (${code})`;
                sel.appendChild(opt);
            });
        }
    } catch {}
    const box = $('linkedWalletsBox');
    box.innerHTML = '<div class="stat-label">Đang tải ví liên kết...</div>';
    try {
        const rw = await api('/api/huydaixuvn/lc79/wallets');
        const list = (rw.ok && rw.data?.trang_thai) ? (rw.data.vi_da_lien_ket || []) : [];
        if (!list.length) { box.innerHTML = '<div class="stat-label">Chưa có ví liên kết.</div>'; return; }
        box.innerHTML = '';
        list.forEach(w => {
            const type = w.type || w.bankType || w.bankCode || '';
            const number = w.number || w.accountNumber || w.account || '';
            const name = w.name || w.accountName || '';
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'wallet-item';
            btn.innerHTML = `<div><b class="mono">${type}</b> · <span class="mono">${number}</span><div class="stat-label">${name}</div></div><span style="color:var(--primary);font-size:12px;font-weight:700;">Chọn</span>`;
            btn.onclick = () => {
                $('withdrawTypeInput').value = type;
                $('withdrawNumberInput').value = number;
                $('withdrawNameInput').value = name;
                $('withdrawBankSelect').value = type;
            };
            box.appendChild(btn);
        });
    } catch { box.innerHTML = '<div class="stat-label">Không tải được ví liên kết.</div>'; }
}

$('withdrawBankSelect').addEventListener('change', () => {
    $('withdrawTypeInput').value = $('withdrawBankSelect').value;
});

$('withdrawSubmitBtn').addEventListener('click', async () => {
    if (!S.hdxToken) return toast('Vui lòng đăng nhập', 'error');
    const type = $('withdrawTypeInput').value.trim();
    const number = $('withdrawNumberInput').value.trim();
    const name = $('withdrawNameInput').value.trim().toUpperCase();
    const amount = parseInt($('withdrawAmountInput').value || '0', 10);
    const otp = $('withdrawOtpInput').value.trim();
    if (!type || !number || !name || !amount) return toast('Nhập đủ thông tin rút tiền', 'error');
    $('withdrawSubmitBtn').disabled = true;
    $('withdrawSubmitBtn').textContent = 'Đang xử lý...';
    try {
        const r = await api('/api/huydaixuvn/lc79/withdraw', {
            method: 'POST',
            body: { type, number, name, amount, otp },
        });
        if (r.ok && r.data?.trang_thai) {
            toast(r.data.thong_bao || 'Rút tiền thành công', 'success');
            if (r.data.current_money != null && S.account) {
                S.account.vinTotal = r.data.current_money;
                renderAccount();
            }
        } else {
            toast(r.data?.thong_bao || r.data?.loi || 'Rút tiền thất bại', 'error');
        }
    } catch (e) { toast('Lỗi kết nối: ' + e.message, 'error'); }
    finally {
        $('withdrawSubmitBtn').disabled = false;
        $('withdrawSubmitBtn').textContent = 'Xác nhận rút tiền';
    }
});

/* ---------------- GIFTCODE ---------------- */
$('redeemCodeBtn').addEventListener('click', async () => {
    if (!S.hdxToken) return toast('Vui lòng đăng nhập', 'error');
    const code = $('giftcodeInput').value.trim().toUpperCase();
    const msg = $('giftcodeMsg');
    hide('giftcodeMsg');
    if (!code) return toast('Vui lòng nhập mã code', 'error');
    $('redeemCodeBtn').disabled = true;
    $('redeemCodeBtn').textContent = 'Đang nhập...';
    try {
        const r = await api('/api/huydaixuvn/lc79/giftcode', { params: { code } });
        if (r.ok && r.data?.trang_thai) {
            msg.className = 'alert alert-success';
            msg.textContent = r.data.thong_bao || 'Nhập mã thành công!';
            $('giftcodeInput').value = '';
        } else {
            msg.className = 'alert alert-error';
            msg.textContent = r.data?.loi || r.data?.thong_bao || 'Nhập mã thất bại';
        }
        show('giftcodeMsg');
    } catch (e) {
        msg.className = 'alert alert-error';
        msg.textContent = 'Lỗi kết nối: ' + e.message;
        show('giftcodeMsg');
    } finally {
        $('redeemCodeBtn').disabled = false;
        $('redeemCodeBtn').textContent = 'Nhập code ngay';
    }
});

/* ---------------- DOCS ---------------- */
function updateDocUrls() {
    const origin = window.location.origin;
    const base = origin + '/api/huydaixuvn/lc79';
    const tk = S.hdxToken || 'hdx-{token}';
    txt('baseOriginCode', origin);
    const items = [
        ['1. Login Info', 'GET', `${base}/login?token=${tk}`],
        ['2. JWT & Access Token', 'GET', `${base}/jwt?token=${tk}`],
        ['3. VIP Point', 'GET', `${base}/vippoint?token=${tk}`],
        ['4. Nhập Giftcode', 'GET/POST', `${base}/giftcode?token=${tk}&code=PUNICMCOG`],
        ['5. Nạp QR (Cash-in)', 'GET/POST', `${base}/cashin?token=${tk}&amount=200000`],
        ['6. Danh sách ngân hàng', 'GET', `${base}/banks?token=${tk}`],
        ['7. Ví liên kết', 'GET', `${base}/wallets?token=${tk}`],
        ['8. Rút tiền', 'POST/GET', `${base}/withdraw?token=${tk}&type=MBB&number=101072011&name=NGUYENVANA&amount=200000&otp=`],
    ];
    $('docsList').innerHTML = items.map(([title, method, url], i) => `
        <div class="doc-item">
            <div class="row-between">
                <b style="font-size:13px;">${title}</b>
                <div style="display:flex;gap:6px;align-items:center;">
                    <span class="method">${method}</span>
                    <button class="btn btn-sm btn-outline" data-copy="docUrl${i}">Copy</button>
                </div>
            </div>
            <div id="docUrl${i}" class="token-box mono">${url}</div>
        </div>
    `).join('');
}

(async function boot() {
    renderAccount();
    updateDocUrls();
    await restoreSession();
})();
</script>
</body>
</html>
"""


def generate_hdx_token() -> str:
    return f"hdx-{secrets.token_hex(20)}"


def ensure_md5(password: str) -> str:
    pw = password.strip()
    if len(pw) == 32 and all(c in '0123456789abcdefABCDEF' for c in pw):
        return pw.lower()
    return hashlib.md5(pw.encode('utf-8')).hexdigest()


def decode_session_key(session_key: str) -> dict:
    if not session_key:
        return {}
    try:
        padded = session_key + '=' * (-len(session_key) % 4)
        decoded_str = base64.b64decode(padded).decode('utf-8')
        return json.loads(decoded_str)
    except Exception:
        return {}


def parse_json_safe(resp):
    text = (resp.text or '').strip()
    if not text:
        return None, f'Phản hồi rỗng (HTTP {resp.status_code})'
    try:
        return resp.json(), None
    except ValueError:
        return None, f'Phản hồi không phải JSON (HTTP {resp.status_code}): {text[:200]}'


# ---------------- VIP LOGIC ----------------

def normalize_ranks(raw_ranks, fallback_ranks=None) -> list:
    for cand in (raw_ranks, fallback_ranks, DEFAULT_RANKS):
        if not isinstance(cand, (list, tuple)) or len(cand) < 2:
            continue
        try:
            vals = [float(x) for x in cand]
        except (TypeError, ValueError):
            continue
        if vals[0] == 0 and all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)):
            return vals
    return [float(x) for x in DEFAULT_RANKS]


def derive_level_from_point(point: float, ranks: list) -> int:
    level = 1
    for i, r in enumerate(ranks):
        if point >= r:
            level = i + 1
        else:
            break
    return max(1, min(level, len(ranks)))


def compute_vip_progress(point, cur_level, ranks):
    max_level = len(ranks)
    cur_level = max(1, min(int(cur_level), max_level))
    if cur_level < max_level:
        current_floor = ranks[cur_level - 1]
        next_target = ranks[cur_level]
        next_level = cur_level + 1
        points_needed = max(0.0, next_target - point)
        span = max(1.0, next_target - current_floor)
        progress_pct = min(100.0, max(0.0, ((point - current_floor) / span) * 100.0))
    else:
        current_floor = ranks[max_level - 1]
        next_target = ranks[max_level - 1]
        next_level = cur_level
        points_needed = 0.0
        progress_pct = 100.0
    return cur_level, next_level, current_floor, next_target, points_needed, progress_pct


def fetch_vippoint(access_token, jwt_token, fallback_level=0, fallback_ranks=None):
    params = {'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**COMMON_HEADERS, 'Host': 'wlb.tele68.com', 'Authorization': f'Bearer {jwt_token}'}
    resp = requests.get(VIPPOINT_URL, params=params, headers=headers, timeout=15)
    vip_json, err = parse_json_safe(resp)
    if vip_json is None:
        raise ValueError(err)
    if resp.status_code >= 400:
        raise ValueError(vip_json.get('message') or f'HTTP {resp.status_code}')
    ranks = normalize_ranks(vip_json.get('ranks'), fallback_ranks)
    point = float(vip_json.get('point', 0) or 0)
    point_exchangeable = float(vip_json.get('pointExchangeable', 0) or 0)
    raw_level = vip_json.get('level')
    cur_level = int(raw_level) if raw_level is not None else int(fallback_level or 1)
    if point > 0:
        cur_level = derive_level_from_point(point, ranks)
    cur_level, next_level, current_floor, next_target, points_needed, progress_pct = compute_vip_progress(point, cur_level, ranks)
    return {
        'level': cur_level, 'nextLevel': next_level, 'currentFloor': current_floor,
        'nextTarget': next_target, 'point': point, 'pointExchangeable': point_exchangeable,
        'pointsNeeded': round(points_needed, 5), 'progressPercent': round(progress_pct, 2),
        'ranks': ranks,
        'bonusAmount': vip_json.get('bonusAmount', []),
        'exchangeRatio': vip_json.get('exchangeRatio', []),
        'bonusClaimed': vip_json.get('bonusClaimed', []),
    }


def build_fallback_vip(level, ranks, point=0.0):
    ranks = normalize_ranks(ranks)
    point = float(point or 0)
    cur_level = int(level or 1)
    if point > 0:
        cur_level = derive_level_from_point(point, ranks)
    cur_level, next_level, current_floor, next_target, points_needed, progress_pct = compute_vip_progress(point, cur_level, ranks)
    return {
        'level': cur_level, 'nextLevel': next_level, 'currentFloor': current_floor,
        'nextTarget': next_target, 'point': point, 'pointExchangeable': 0.0,
        'pointsNeeded': round(points_needed, 5), 'progressPercent': round(progress_pct, 2),
        'ranks': ranks, 'bonusAmount': [], 'exchangeRatio': [], 'bonusClaimed': [],
    }


# ---------------- LOGIN / JWT ----------------

def perform_login(username, password):
    pw_md5 = ensure_md5(password)
    params = {'c': '3', 'un': username.strip(), 'pw': pw_md5, 'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': ''}
    resp = requests.get(LOGIN_URL, params=params, headers=COMMON_HEADERS, timeout=15)
    data, err = parse_json_safe(resp)
    if data is None:
        return {
            'success': False,
            'errorCode': resp.status_code,
            'message': 'Máy chủ đăng nhập trả về dữ liệu lỗi.',
            'detail': err,
        }
    if resp.status_code >= 400 or not data.get('success'):
        err_code = data.get('errorCode', resp.status_code)
        err_msg = data.get('message') or f'Đăng nhập thất bại (Mã lỗi: {err_code})'
        return {
            'success': False,
            'errorCode': err_code,
            'message': err_msg,
            'detail': json.dumps(data, ensure_ascii=False)[:300] if not data.get('message') else '',
        }
    access_token = (data.get('accessToken') or '').strip()
    if not access_token:
        return {
            'success': False,
            'errorCode': 'NO_ACCESS_TOKEN',
            'message': 'Không nhận được accessToken từ LC79.',
            'detail': json.dumps(data, ensure_ascii=False)[:300],
        }
    session_key = data.get('sessionKey', '')
    session_info = decode_session_key(session_key)
    nickname = session_info.get('nickname') or username.strip()
    return {
        'success': True,
        'nickname': nickname,
        'accessToken': access_token,
        'sessionKey': session_key,
        'curLevel': data.get('curLevel', 0),
        'levelRatio': data.get('levelRatio') or DEFAULT_RANKS,
        'account': {
            'nickname': nickname,
            'vinTotal': session_info.get('vinTotal', 0),
            'xuTotal': session_info.get('xuTotal', 0),
            'sessionVippoint': session_info.get('vippoint', 0),
            'ipAddress': session_info.get('ipAddress', ''),
            'createTime': session_info.get('createTime', ''),
        },
    }


def fetch_jwt_token(nickname, access_token):
    if not nickname or not access_token:
        return {'success': False, 'message': 'Thiếu nickName hoặc accessToken.'}
    headers = {**JSON_HEADERS, 'Host': 'wlb.tele68.com', 'Authorization': 'Bearer null'}
    payload = {'nickName': nickname, 'accessToken': access_token}
    resp = requests.post(AUTH_LOGIN_URL, json=payload, headers=headers, timeout=15)
    data, err = parse_json_safe(resp)
    if data is None:
        return {
            'success': False,
            'message': 'Máy chủ JWT trả về dữ liệu lỗi.',
            'detail': err,
        }
    jwt_token = data.get('token')
    if not jwt_token and isinstance(data.get('data'), dict):
        jwt_token = data['data'].get('token')
    if resp.status_code >= 400 or not jwt_token:
        return {
            'success': False,
            'message': data.get('message') or f'Không nhận được JWT token (HTTP {resp.status_code}).',
            'detail': json.dumps(data, ensure_ascii=False)[:300],
            'raw': data,
        }
    return {'success': True, 'jwtToken': jwt_token, 'raw': data}


# ---------------- GIFTCODE / BANK / WALLET / WITHDRAW / CASHIN ----------------

def redeem_giftcode(access_token, jwt_token, code):
    code = (code or '').strip().upper()
    if not code:
        return {'success': False, 'statusCode': 400, 'message': 'Vui lòng nhập mã code LC79.', 'error': 'Bad Request'}
    params = {'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**JSON_HEADERS, 'Host': 'gameapi.tele68.com', 'Authorization': f'Bearer {jwt_token}'}
    resp = requests.post(GIFTCODE_URL, params=params, json={'code': code, 'captcha': ''}, headers=headers, timeout=15)
    data, err = parse_json_safe(resp)
    if data is None:
        return {'success': False, 'statusCode': resp.status_code, 'message': f'Phản hồi không hợp lệ ({err})', 'error': 'Invalid Response'}
    status_code = data.get('statusCode', resp.status_code)
    is_ok = (resp.status_code == 200 and status_code in (None, 200) and not data.get('error'))
    return {'success': bool(is_ok), 'statusCode': status_code,
            'message': data.get('message') or ('Nhập mã thành công!' if is_ok else 'Nhập mã thất bại.'),
            'error': data.get('error', '' if is_ok else 'Bad Request'), 'data': data}


def fetch_list_banks(access_token, jwt_token):
    params = {'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**COMMON_HEADERS, 'Host': 'wlb.tele68.com'}
    if jwt_token:
        headers['Authorization'] = f'Bearer {jwt_token}'
    try:
        resp = requests.get(LIST_BANK_URL, params=params, headers=headers, timeout=15)
    except requests.RequestException as exc:
        return {'success': False, 'error': f'Lỗi list-bank: {exc}', 'data': []}
    data, err = parse_json_safe(resp)
    if data is None:
        return {'success': False, 'error': f'list-bank: {err}', 'data': []}
    if isinstance(data, list):
        return {'success': True, 'data': data}
    if isinstance(data, dict):
        for k in ('data', 'banks', 'listBank', 'bankList', 'list'):
            if isinstance(data.get(k), list):
                return {'success': True, 'data': data[k]}
    return {'success': False, 'error': 'list-bank: format unknown', 'data': []}


def fetch_linked_wallets(access_token, jwt_token):
    if not jwt_token:
        return {'success': False, 'error': 'Thiếu jwt_token', 'data': []}
    params = {'type': 'bank', 'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**COMMON_HEADERS, 'Host': 'gameapi.tele68.com', 'Authorization': f'Bearer {jwt_token}'}
    try:
        resp = requests.get(WALLET_USED_URL, params=params, headers=headers, timeout=15)
    except requests.RequestException as exc:
        return {'success': False, 'error': f'Lỗi wallet-used: {exc}', 'data': []}
    if resp.status_code in (200, 204) and not (resp.text or '').strip():
        return {'success': True, 'data': []}
    data, err = parse_json_safe(resp)
    if data is None:
        return {'success': False, 'error': f'wallet-used: {err}', 'data': []}
    if isinstance(data, list):
        return {'success': True, 'data': data}
    if isinstance(data, dict):
        for k in ('data', 'wallets', 'walletUsed', 'list'):
            if isinstance(data.get(k), list):
                return {'success': True, 'data': data[k]}
    return {'success': False, 'error': 'wallet-used: format unknown', 'data': []}


def perform_withdraw(access_token, jwt_token, bank_type, number, name, amount, otp=''):
    bank_type = (bank_type or '').strip().upper()
    number = (number or '').strip()
    name = (name or '').strip().upper()
    otp = (otp or '').strip()
    if not bank_type or not number or not name or not amount or int(amount) <= 0:
        return {'success': False, 'code': 400, 'message': 'Thiếu thông tin rút tiền.', 'current_money': None, 'raw': {}}
    params = {'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**JSON_HEADERS, 'Host': 'gameapi.tele68.com', 'Authorization': f'Bearer {jwt_token}'}
    payload = {'type': bank_type, 'number': number, 'name': name, 'amount': int(amount), 'otp': otp}
    try:
        resp = requests.post(CASHOUT_BANK_URL, params=params, json=payload, headers=headers, timeout=15)
    except requests.RequestException as exc:
        return {'success': False, 'code': -1, 'message': f'Lỗi cash-out: {exc}', 'current_money': None, 'raw': {}}
    data, err = parse_json_safe(resp)
    if data is None:
        return {'success': False, 'code': resp.status_code, 'message': f'Phản hồi không hợp lệ ({err})', 'current_money': None, 'raw': {}}
    code = data.get('code')
    message = data.get('message', '')
    current_money = data.get('current_money')
    is_ok = (resp.status_code in (200, 201) and (code is None or (isinstance(code, (int, float)) and code >= 0))
             and not any(bad in (message or '').lower() for bad in ('chưa đủ điều kiện', 'không hợp lệ', 'thất bại', 'lỗi', 'không đủ')))
    return {'success': bool(is_ok), 'code': code,
            'message': message or ('Rút tiền thành công!' if is_ok else 'Rút tiền thất bại.'),
            'current_money': current_money, 'raw': data}


def perform_cashin(access_token, jwt_token, amount):
    if not amount or int(amount) <= 0:
        return {'success': False, 'code': 400, 'message': 'Số tiền nạp phải lớn hơn 0.', 'data': {}}
    params = {'amount': int(amount), 'cp': 'R', 'cl': 'R', 'pf': 'ios', 'at': access_token}
    headers = {**COMMON_HEADERS, 'Host': 'gameapi.tele68.com', 'Authorization': f'Bearer {jwt_token}'}
    try:
        resp = requests.get(CASHIN_BANK_URL, params=params, headers=headers, timeout=15)
    except requests.RequestException as exc:
        return {'success': False, 'code': -1, 'message': f'Lỗi cash-in: {exc}', 'data': {}}
    data, err = parse_json_safe(resp)
    if data is None:
        return {'success': False, 'code': resp.status_code, 'message': f'Phản hồi không hợp lệ ({err})', 'data': {}}
    code = data.get('code')
    message = data.get('message', '')
    payload_data = data.get('data') if isinstance(data.get('data'), dict) else {}
    is_ok = (resp.status_code in (200, 201) and (code == 0 or code is None or (isinstance(code, (int, float)) and code >= 0)) and bool(payload_data))
    return {'success': bool(is_ok), 'code': code,
            'message': message or ('Tạo mã QR thành công!' if is_ok else 'Tạo mã QR thất bại.'),
            'data': payload_data, 'raw': data}


# ---------------- PAYLOADS / SESSION ----------------

def build_compact_vip_payload(session_record):
    acc = session_record['account']
    vip = session_record['vip']
    return {
        'trang_thai': True, 'api_version': API_VERSION,
        'tai_khoan': acc.get('nickname', ''),
        'so_du_vin': acc.get('vinTotal', 0), 'so_du_xu': acc.get('xuTotal', 0),
        'vip_hien_tai': vip.get('level', 1), 'vip_tiep_theo': vip.get('nextLevel', 1),
        'moc_vip_hien_tai': vip.get('currentFloor', 0),
        'diem_vippoint': vip.get('point', 0), 'diem_doi_thuong': vip.get('pointExchangeable', 0),
        'diem_can_len_vip': vip.get('pointsNeeded', 0), 'moc_vip_tiep_theo': vip.get('nextTarget', 0),
        'tien_do_phan_tram': vip.get('progressPercent', 0),
        'access_token': session_record['tokens'].get('accessToken', ''),
        'jwt_token': session_record['tokens'].get('jwtToken', ''),
    }


def get_session_by_token():
    token = (request.args.get('token') or request.headers.get('X-HDX-Token') or '').strip()
    if not token:
        return None, (jsonify({'trang_thai': False, 'loi': 'Thieu tham so token', 'success': False}), 400)
    record = SESSION_STORE.get(token)
    if not record:
        return None, (jsonify({'trang_thai': False, 'loi': 'Token khong hop le hoac het phien', 'success': False}), 401)
    return record, None


# ---------------- ROUTES ----------------

@app.after_request
def add_no_cache(resp):
    if request.path == '/' or request.path.endswith('.html'):
        resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        resp.headers['Pragma'] = 'no-cache'
        resp.headers['Expires'] = '0'
    return resp


@app.route('/')
def index():
    return Response(HTML_PAGE, mimetype='text/html; charset=utf-8')


@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({'ok': True, 'api_version': API_VERSION})


@app.route('/api/login', methods=['POST'])
def api_login():
    payload = request.get_json(silent=True) or {}
    username = (payload.get('username') or payload.get('un') or '').strip()
    password = (payload.get('password') or payload.get('pw') or '').strip()
    if not username or not password:
        return jsonify({'success': False, 'message': 'Vui lòng nhập đầy đủ tài khoản và mật khẩu.'}), 400
    try:
        login_res = perform_login(username, password)
        if not login_res.get('success'):
            return jsonify(login_res), 401
        token_res = fetch_jwt_token(login_res['nickname'], login_res['accessToken'])
        if not token_res.get('success'):
            return jsonify(token_res), 401
        try:
            vip_data = fetch_vippoint(login_res['accessToken'], token_res['jwtToken'], login_res['curLevel'], login_res['levelRatio'])
        except Exception:
            vip_data = build_fallback_vip(login_res['curLevel'], login_res['levelRatio'], login_res['account'].get('sessionVippoint', 0) or 0)
        hdx_token = generate_hdx_token()
        SESSION_STORE[hdx_token] = {
            'hdxToken': hdx_token, 'account': login_res['account'], 'vip': vip_data,
            'tokens': {'accessToken': login_res['accessToken'], 'jwtToken': token_res['jwtToken']},
        }
        return jsonify({'success': True, 'api_version': API_VERSION, 'hdxToken': hdx_token,
                        'account': login_res['account'], 'vip': vip_data,
                        'tokens': {'accessToken': login_res['accessToken'], 'jwtToken': token_res['jwtToken']}})
    except requests.RequestException as exc:
        return jsonify({'success': False, 'message': 'Lỗi kết nối LC79.', 'detail': str(exc)}), 502
    except Exception as exc:
        return jsonify({'success': False, 'message': 'Lỗi xử lý.', 'detail': str(exc)}), 500


@app.route('/api/restore', methods=['POST'])
def api_restore():
    body = request.get_json(silent=True) or {}
    access = (body.get('accessToken') or '').strip()
    jwt = (body.get('jwtToken') or '').strip()
    nickname = (body.get('nickname') or '').strip()
    if not access or not jwt or not nickname:
        return jsonify({'success': False, 'message': 'Thiếu token để khôi phục phiên.'}), 400
    try:
        vip_data = fetch_vippoint(access, jwt, fallback_level=1, fallback_ranks=DEFAULT_RANKS)
    except Exception as exc:
        return jsonify({'success': False, 'message': 'Token đã hết hạn hoặc không hợp lệ.', 'detail': str(exc)}), 401
    acc_in = body.get('account') if isinstance(body.get('account'), dict) else {}
    account = {
        'nickname': nickname,
        'vinTotal': acc_in.get('vinTotal', 0),
        'xuTotal': acc_in.get('xuTotal', 0),
        'sessionVippoint': acc_in.get('sessionVippoint', 0),
        'ipAddress': acc_in.get('ipAddress', ''),
        'createTime': acc_in.get('createTime', ''),
    }
    hdx = generate_hdx_token()
    SESSION_STORE[hdx] = {
        'hdxToken': hdx, 'account': account, 'vip': vip_data,
        'tokens': {'accessToken': access, 'jwtToken': jwt},
    }
    return jsonify({'success': True, 'api_version': API_VERSION, 'hdxToken': hdx,
                    'account': account, 'vip': vip_data,
                    'tokens': {'accessToken': access, 'jwtToken': jwt}})


@app.route('/api/huydaixuvn/lc79/me', methods=['GET'])
def hdx_lc79_me():
    record, err = get_session_by_token()
    if err:
        return err
    try:
        record['vip'] = fetch_vippoint(record['tokens']['accessToken'], record['tokens']['jwtToken'],
                                       record['vip'].get('level', 1), record['vip'].get('ranks'))
    except Exception:
        pass
    return jsonify({'success': True, 'api_version': API_VERSION, 'hdxToken': record['hdxToken'],
                    'account': record['account'], 'vip': record['vip'], 'tokens': record['tokens']})


@app.route('/api/huydaixuvn/lc79/login', methods=['GET'])
def hdx_lc79_login():
    record, err = get_session_by_token()
    if err:
        return err
    try:
        record['vip'] = fetch_vippoint(record['tokens']['accessToken'], record['tokens']['jwtToken'],
                                       record['vip'].get('level', 1), record['vip'].get('ranks'))
    except Exception:
        pass
    compact = build_compact_vip_payload(record)
    return app.response_class(response=json.dumps(compact, ensure_ascii=False, separators=(',', ':')),
                              status=200, mimetype='application/json; charset=utf-8')


@app.route('/api/huydaixuvn/lc79/jwt', methods=['GET'])
def hdx_lc79_jwt():
    record, err = get_session_by_token()
    if err:
        return err
    payload = {'trang_thai': True, 'api_version': API_VERSION,
               'tai_khoan': record['account'].get('nickname', ''),
               'access_token': record['tokens'].get('accessToken', ''),
               'jwt_token': record['tokens'].get('jwtToken', '')}
    return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                              status=200, mimetype='application/json; charset=utf-8')


@app.route('/api/huydaixuvn/lc79/vippoint', methods=['GET'])
def hdx_lc79_vippoint():
    record, err = get_session_by_token()
    if err:
        return err
    try:
        record['vip'] = fetch_vippoint(record['tokens']['accessToken'], record['tokens']['jwtToken'],
                                       record['vip'].get('level', 1), record['vip'].get('ranks'))
    except Exception:
        pass
    compact = build_compact_vip_payload(record)
    return app.response_class(response=json.dumps(compact, ensure_ascii=False, separators=(',', ':')),
                              status=200, mimetype='application/json; charset=utf-8')


@app.route('/api/huydaixuvn/lc79/giftcode', methods=['GET', 'POST'])
def hdx_lc79_giftcode():
    record, err = get_session_by_token()
    if err:
        return err
    if request.method == 'GET':
        code = (request.args.get('code') or '').strip()
    else:
        body = request.get_json(silent=True) or {}
        code = (body.get('code') or request.args.get('code') or '').strip()
    if not code:
        return jsonify({'trang_thai': False, 'loi': 'Thieu tham so code'}), 400
    try:
        res = redeem_giftcode(record['tokens']['accessToken'], record['tokens']['jwtToken'], code)
        payload = {'trang_thai': bool(res.get('success')), 'api_version': API_VERSION,
                   'ma_code': code.upper(), 'status_code': res.get('statusCode'),
                   'thong_bao': res.get('message', ''),
                   'loi': res.get('error', '') or ('' if res.get('success') else res.get('message', ''))}
        return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                                  status=200, mimetype='application/json; charset=utf-8')
    except requests.RequestException as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi kết nối: {exc}'}), 502
    except Exception as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi xử lý: {exc}'}), 500


@app.route('/api/huydaixuvn/lc79/banks', methods=['GET'])
def hdx_lc79_banks():
    record, err = get_session_by_token()
    if err:
        return err
    res = fetch_list_banks(record['tokens']['accessToken'], record['tokens']['jwtToken'])
    if not res.get('success'):
        return jsonify({'trang_thai': False, 'loi': res.get('error', 'Lỗi tải list bank'), 'ngan_hang': []}), 502
    banks = res.get('data', [])
    payload = {'trang_thai': True, 'api_version': API_VERSION, 'so_luong': len(banks), 'ngan_hang': banks}
    return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                              status=200, mimetype='application/json; charset=utf-8')


@app.route('/api/huydaixuvn/lc79/wallets', methods=['GET'])
def hdx_lc79_wallets():
    record, err = get_session_by_token()
    if err:
        return err
    res = fetch_linked_wallets(record['tokens']['accessToken'], record['tokens']['jwtToken'])
    if not res.get('success'):
        return jsonify({'trang_thai': False, 'loi': res.get('error', 'Lỗi tải ví'), 'vi_da_lien_ket': []}), 502
    wallets = res.get('data', [])
    payload = {'trang_thai': True, 'api_version': API_VERSION, 'so_luong': len(wallets), 'vi_da_lien_ket': wallets}
    return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                              status=200, mimetype='application/json; charset=utf-8')


@app.route('/api/huydaixuvn/lc79/withdraw', methods=['GET', 'POST'])
def hdx_lc79_withdraw():
    record, err = get_session_by_token()
    if err:
        return err
    if request.method == 'GET':
        bank_type = (request.args.get('type') or request.args.get('bank') or '').strip()
        number = (request.args.get('number') or '').strip()
        name = (request.args.get('name') or '').strip()
        amount_raw = request.args.get('amount') or '0'
        otp = (request.args.get('otp') or '').strip()
    else:
        body = request.get_json(silent=True) or {}
        bank_type = (body.get('type') or body.get('bank') or request.args.get('type') or '').strip()
        number = (body.get('number') or request.args.get('number') or '').strip()
        name = (body.get('name') or request.args.get('name') or '').strip()
        amount_raw = body.get('amount') or request.args.get('amount') or '0'
        otp = (body.get('otp') or request.args.get('otp') or '').strip()
    try:
        amount = int(float(str(amount_raw).replace(',', '').replace('.', '') or 0))
    except (TypeError, ValueError):
        amount = 0
    if not bank_type or not number or not name or amount <= 0:
        return jsonify({'trang_thai': False, 'loi': 'Thieu thong tin rut tien'}), 400
    try:
        res = perform_withdraw(record['tokens']['accessToken'], record['tokens']['jwtToken'],
                               bank_type, number, name, amount, otp)
        payload = {'trang_thai': bool(res.get('success')), 'api_version': API_VERSION,
                   'code': res.get('code'), 'thong_bao': res.get('message', ''),
                   'current_money': res.get('current_money'),
                   'loi': '' if res.get('success') else res.get('message', ''),
                   'chi_tiet': res.get('raw', {})}
        return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                                  status=200, mimetype='application/json; charset=utf-8')
    except requests.RequestException as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi kết nối: {exc}'}), 502
    except Exception as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi xử lý: {exc}'}), 500


@app.route('/api/huydaixuvn/lc79/cashin', methods=['GET', 'POST'])
def hdx_lc79_cashin():
    record, err = get_session_by_token()
    if err:
        return err
    if request.method == 'GET':
        amount_raw = request.args.get('amount') or '0'
    else:
        body = request.get_json(silent=True) or {}
        amount_raw = body.get('amount') or request.args.get('amount') or '0'
    try:
        amount = int(float(str(amount_raw).replace(',', '').replace('.', '') or 0))
    except (TypeError, ValueError):
        amount = 0
    if amount <= 0:
        return jsonify({'trang_thai': False, 'loi': 'Thieu tham so amount'}), 400
    try:
        res = perform_cashin(record['tokens']['accessToken'], record['tokens']['jwtToken'], amount)
        data = res.get('data') or {}
        qr_b64 = data.get('qr_base64') or data.get('qr') or ''
        qr_image_url = qr_b64 if str(qr_b64).startswith('data:image') else (f'data:image/png;base64,{qr_b64}' if qr_b64 else '')
        payload = {'trang_thai': bool(res.get('success')), 'api_version': API_VERSION,
                   'so_tien': amount, 'code': res.get('code'),
                   'thong_bao': res.get('message', ''),
                   'loi': '' if res.get('success') else res.get('message', ''),
                   'ngan_hang': data.get('type', ''),
                   'so_tai_khoan': data.get('receiver', ''),
                   'ten_tai_khoan': data.get('name', ''),
                   'noi_dung': data.get('msg', ''),
                   'qr_base64': qr_b64, 'qr_image_url': qr_image_url,
                   'url': data.get('url', ''), 'qr_link': data.get('qr_link', ''),
                   'random_number': data.get('random_number'),
                   'list_bank': data.get('list_bank', []),
                   'het_han': data.get('expired', 0), 'chi_tiet': data}
        return app.response_class(response=json.dumps(payload, ensure_ascii=False, separators=(',', ':')),
                                  status=200, mimetype='application/json; charset=utf-8')
    except requests.RequestException as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi kết nối: {exc}'}), 502
    except Exception as exc:
        return jsonify({'trang_thai': False, 'loi': f'Lỗi xử lý: {exc}'}), 500


if __name__ == '__main__':
    print(f'HuyDaiXuVN LC79 Server v{API_VERSION} chạy tại: http://127.0.0.1:5000')
    app.run(host='0.0.0.0', port=5000, debug=False)