# -*- coding: utf-8 -*-
"""组会要求落地功能综合验证：候补/递补、扫码签到、自动发证、活动来源、读者身份。
运行：.venv/Scripts/python.exe tests/test_meeting_features.py
"""
import io
import json
import urllib.request

BASE = "http://127.0.0.1:8000/api/v1"


def call(method, path, token=None, payload=None, raw=False):
    req = urllib.request.Request(BASE + path, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    data = json.dumps(payload).encode() if payload is not None else (b"{}" if method in ("POST", "PATCH") else None)
    try:
        r = urllib.request.urlopen(req, data, timeout=30)
        body = r.read()
    except urllib.error.HTTPError as e:
        body = e.read()
    if raw:
        return body
    d = json.loads(body.decode())
    return d.get("code"), d.get("data"), d.get("message")


def login(account):
    code, data, _ = call("POST", "/auth/login", payload={"student_no": account, "password": "123456"})
    assert code == 0, f"登录失败 {account}"
    return data["token"]


print("=== 1. 登录 ===")
admin = login("admin")
s1 = login("2025211994")  # 林晓（学生）
s2 = login("2025211987")  # Alice（学生）
print("admin / 林晓 / Alice 登录 OK")

print("\n=== 2. 创建社会阅读推广活动（capacity=1，候补开启，签退开启） ===")
from datetime import datetime, timedelta, timezone
_start = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
_end = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()
code, act, msg = call("POST", "/activities", admin, {
    "title": "测试-城市阅读周社会推广专场",
    "category": "reading_share",
    "scope": "social",
    "summary": "组会功能验证用活动",
    "location": "图书馆一层大厅",
    "start_at": _start,
    "end_at": _end,
    "capacity": 1,
    "allow_waitlist": True,
    "checkout_enabled": True,
})
assert code == 0, f"创建失败: {msg}"
aid = act["activity_id"]
print("活动创建 OK:", aid, "scope =", act["scope"])

code, _, msg = call("POST", f"/activities/{aid}/submit", admin, {"remark": "验证"})
assert code == 0, f"提交审批失败: {msg}"
code, _, msg = call("POST", f"/activities/{aid}/review", admin, {"approved": True, "level": "school"})
assert code == 0, f"审批失败: {msg}"
print("提交审批 + 定级校级发布 OK")

print("\n=== 3. 候补机制：s1 报名占满名额，s2 报名应进候补 ===")
code, r1, msg = call("POST", f"/activities/{aid}/signups", s1)
assert code == 0 and r1["status"] == "approved", f"s1 报名异常: {msg} {r1}"
code, r2, msg = call("POST", f"/activities/{aid}/signups", s2)
assert code == 0 and r2["status"] == "waitlisted", f"s2 应进入候补: {msg} {r2}"
print("s1 正式报名 OK；s2 进入候补 OK ->", msg)

print("\n=== 4. s1 取消报名 -> s2 应自动递补 ===")
code, r, msg = call("POST", f"/activities/{aid}/signups/cancel", s1)
assert code == 0, f"取消失败: {msg}"
assert r.get("promoted_user_notified") is True, f"应触发递补: {r}"
# 校验名额与 s2 的递补状态
code, act, _ = call("GET", f"/activities/{aid}", s2)
assert act["signup_count"] == 1, f"名额应回到 1: {act['signup_count']}"
assert act["my_signup"] and act["my_signup"]["status"] == "approved", "s2 应已递补为正式报名"
print("自动递补 OK，名额 =", act["signup_count"], "候补 =", act["waitlist_count"])

print("\n=== 5. 扫码签到：生成签到码 -> 无码签到被拒 -> 带码签到成功 ===")
code, ck, msg = call("POST", f"/activities/{aid}/checkin-code", admin)
assert code == 0 and ck["checkin_code"], f"签到码生成失败: {msg}"
assert ck["checkin_qrcode_svg"].lstrip().startswith("<?xml") or "<svg" in ck["checkin_qrcode_svg"], "二维码 SVG 缺失"
print("签到码:", ck["checkin_code"], "| 二维码 SVG 长度:", len(ck["checkin_qrcode_svg"]))

code, _, msg = call("POST", f"/activities/{aid}/checkin", s2, {"code": ""})
assert code != 0 and "签到码" in msg, f"无码应被拒绝: {code} {msg}"
print("无码签到被拒 OK ->", msg)

code, _, msg = call("POST", f"/activities/{aid}/checkin", s2, {"code": "000000"})
assert code != 0, "错码不应通过"
print("错误签到码被拒 OK ->", msg)

code, r, msg = call("POST", f"/activities/{aid}/checkin", s2, {"code": ck["checkin_code"]})
assert code == 0, f"带码签到失败: {msg}"
print("带码签到成功 OK")

print("\n=== 6. 签退 -> 所有活动自动发证（校级=荣誉证书） ===")
code, r, msg = call("POST", f"/activities/{aid}/checkout", s2)
assert code == 0, f"签退失败: {msg}"
cert = r.get("certificate")
assert cert and cert["serial_no"].startswith("ZYYC-2026-S-"), f"证书序列号异常: {r}"
print("证书已发放:", cert["serial_no"])

pdf = call("GET", f"/certificates/{cert['certificate_id']}/pdf", s2, raw=True)
assert pdf[:4] == b"%PDF", "PDF 下载失败"
has_img = b"/Image" in pdf or b"/XObject" in pdf
print(f"PDF 下载 OK（{len(pdf)//1024} KB，内嵌 AI 背景图: {has_img}）")

print("\n=== 7. 我的证书列表 ===")
code, lst, _ = call("GET", "/certificates/mine", s2)
assert code == 0 and lst["total"] >= 1
print("证书列表 OK，共", lst["total"], "张")

print("\n=== 8. 读者身份：注册带 reader_type + 资料更新 ===")
import random
no = f"9{random.randint(10000000, 99999999)}"
code, reg, msg = call("POST", "/auth/register", payload={
    "student_no": no, "name": "读者身份测试", "password": "123456",
    "role": "student", "reader_type": "teacher",
})
assert code == 0, f"注册失败: {msg}"
assert reg["user"]["reader_type"] == "teacher", f"reader_type 未写入: {reg['user']}"
tok = reg["token"]
code, up, msg = call("PATCH", "/users/me", tok, {"reader_type": "other"})
assert code == 0 and up["reader_type"] == "other", f"读者身份更新失败: {msg}"
print("注册写入 reader_type=teacher OK，更新为 other OK")

print("\n" + "=" * 46)
print("全部 8 项验证通过 ✅")
