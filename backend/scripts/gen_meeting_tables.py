"""生成第 3 轮组会两份讨论表格（需求功能清单按用户分类 / 角色权限矩阵）。

运行：.venv/Scripts/python.exe scripts/gen_meeting_tables.py
输出：项目 docs/ 下两个 xlsx；可重复运行覆盖。
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DOCS = Path(__file__).resolve().parents[2] / "docs"

HDR_FILL = PatternFill("solid", fgColor="305496")
HDR_FONT = Font(color="FFFFFF", bold=True, size=11)
SUB_FILL = PatternFill("solid", fgColor="D9E1F2")
TBD_FILL = PatternFill("solid", fgColor="FFF2CC")
DONE_FILL = PatternFill("solid", fgColor="E2EFDA")
NEW_FILL = PatternFill("solid", fgColor="FCE4D6")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_sheet(ws, widths, freeze="A2"):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = freeze
    for c in ws[1]:
        c.fill = HDR_FILL
        c.font = HDR_FONT
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[1].height = 30
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical="center", wrap_text=True)
            c.border = BORDER
    ws.auto_filter.ref = ws.dimensions


def mark_rows(ws, col, keyword, fill):
    for row in ws.iter_rows(min_row=2):
        v = str(row[col - 1].value or "")
        if keyword in v:
            for c in row:
                c.fill = fill


# ---------------------------------------------------------------- 表格一
def build_requirements():
    wb = Workbook()
    ws = wb.active
    ws.title = "需求功能清单"
    headers = [
        "需求编号", "功能点", "使用者", "所属端", "优先级", "目标完成度",
        "负责人", "组会依据/备注", "现状", "本轮动作", "我的理解/增删改(请填写)",
    ]
    ws.append(headers)

    # 使用者重新归类。行 = 原需求 + 管理端补充
    rows = [
        # --- 访客 ---
        ("FR-A01", "活动列表浏览", "访客/读者", "小程序+PC", "P0", "L2", "杨/万", "公开活动列表读取已验证", "已交付", "保留", ""),
        ("FR-A02", "活动详情查看", "访客/读者", "小程序+PC", "P0", "L2", "杨/万", "匿名可读公开详情", "已交付", "保留", ""),
        ("FR-B02", "个性化推荐列表", "访客", "小程序", "P0", "L1(Mock)", "杨/万", "访客强制 Mock，需标 degraded", "已交付", "保留", ""),
        ("FR-新增", "权限申请入口", "访客", "PC", "P1", "L2", "万", "组会：访客可申请权限，管理员审批", "已交付", "保留", ""),

        # --- 读者（学生/教师）---
        ("FR-A03", "活动在线报名", "读者", "小程序", "P0", "L2", "杨", "含名额/重复校验", "已交付", "保留", ""),
        ("FR-A04", "活动扫码签到", "读者", "小程序", "P0", "L2/L1取像", "杨", "组会：优先小程序扫码", "已交付", "保留", ""),
        ("FR-A05", "电子证书查看领取", "读者", "小程序", "P1", "L1", "杨/万", "组会：所有活动都发证", "部分", "配合 FR-A13", ""),
        ("FR-A21", "报名取消与名额回补", "读者", "小程序+PC", "P1", "L2", "万/杨", "组会：提供按钮自主取消", "未实现", "新增", ""),
        ("FR-A17", "报名候补机制", "读者", "后端", "P1", "L1兜底", "万", "组会：自动候补 or 名额释放，待定", "未实现", "新增(待定方案)", ""),
        ("FR-A19", "作品征集投稿", "读者", "小程序+PC", "P1", "L1", "万/杨", "组会：纳入流程，解决成果留存", "未实现", "新增", ""),
        ("FR-B03", "图书详情与馆藏状态", "读者", "双端", "P1", "L1", "万/杨", "", "部分", "保留", ""),
        ("FR-C01", "提问与流式回答", "读者", "小程序", "P0", "L2", "杨/万后端", "", "已交付", "保留", ""),
        ("FR-C02", "多轮上下文对话", "读者", "双端", "P0", "L2", "杨/万", "", "已交付", "保留", ""),
        ("FR-C03", "书目深度解读", "读者", "双端", "P0", "L2", "杨/万后端", "", "已交付", "保留", ""),
        ("FR-C04", "会话历史查看", "读者", "双端", "P1", "L1", "杨/万", "隐私隔离：管理员不可读他人会话", "部分", "保留", ""),
        ("FR-D01", "扫ISBN上架登记", "读者", "小程序", "P0", "L2", "杨", "", "已交付", "保留", ""),
        ("FR-D02", "漂流集市浏览检索", "读者", "小程序", "P0", "L2", "杨", "", "已交付", "保留", ""),
        ("FR-D03", "图书申领与交接确认", "读者", "小程序", "P0", "L2/L1", "杨", "", "已交付", "保留", ""),

        # --- 馆员（活动组织者/普通管理员）---
        ("FR-A06", "活动创建与编辑", "馆员", "PC", "P0", "L2", "万", "", "已交付", "保留", ""),
        ("FR-A07", "活动发布与状态管理", "馆员", "PC", "P0", "L2", "万", "前端提交→后台审核", "已交付", "纳入三级审批改造", ""),
        ("FR-A08", "报名名单管理", "馆员", "PC", "P0", "L2", "万", "导出待补", "已交付", "补导出", ""),
        ("FR-A12", "三级审批流", "馆员/领导", "PC+后端", "P0", "L2", "万", "组会：部门提报→统筹审核→馆长统筹", "未实现", "新增(待模板)", ""),
        ("FR-A18", "活动来源范围字段", "馆员", "PC+后端", "P0", "L2", "万", "组会：馆内+社会阅读推广", "未实现", "新增", ""),
        ("FR-A09", "活动报道编辑发布", "馆员", "PC", "P1", "L1", "万", "", "骨架", "细化", ""),
        ("FR-A10", "获奖公示管理", "馆员", "PC", "P1", "L1", "万", "与 FR-A19 作品征集打通", "骨架", "细化", ""),
        ("FR-A20", "签到/签退后台配置", "馆员", "PC+后端", "P1", "L2", "万/杨", "组会：签退由后台配置", "写死", "改可配置", ""),
        ("FR-D04", "流转轨迹追踪", "馆员", "PC", "P0", "L2", "万", "", "已交付", "保留", ""),
        ("FR-D05", "漂流图书审核下架", "馆员", "PC", "P1", "L1", "万", "", "未实现", "保留", ""),
        ("FR-C05", "AI推文一键生成", "馆员", "PC", "P1", "L2", "万", "已交付超出计划", "已交付", "保留", ""),
        ("FR-B01", "借阅榜单展示", "馆员", "PC", "P0", "L1", "万", "组会：用脱敏聚合统计", "已交付", "明确口径", ""),

        # --- 分管领导（只读/审批/看数据）---
        ("FR-A12-L", "馆长统筹审批节点", "领导", "PC", "P0", "L2", "万", "组会：馆长统筹为审批末级", "未实现", "新增(待模板)", ""),
        ("FR-A13-S", "证书序列号统计入口", "领导", "PC", "P1", "L2", "万", "组会：序列号便于统计", "部分", "补统计入口", ""),
        ("FR-统计", "参与/签到/证书数据看板", "领导", "PC", "P1", "L1", "万", "组会：掌握推广覆盖面与成效", "部分", "新增", ""),

        # --- 系统管理员 ---
        ("FR-E01", "用户身份识别与登录", "管理员", "双端", "P0", "L2", "杨/万", "", "PC已交付", "保留", ""),
        ("FR-E02", "角色与权限控制", "管理员", "双端", "P0", "L2", "万", "15权限点+逐人授予收回", "已交付", "保留", ""),
        ("FR-E07", "读者身份字段", "管理员", "后端", "P1", "L1", "万", "组会：师生统一读者，加身份字段", "未实现", "新增", ""),
        ("FR-E08", "馆藏借阅数据脱敏口径", "管理员", "后端", "P0", "L2", "全员", "组会：不提供个人借阅明细", "部分", "明确口径", ""),
        ("FR-E05", "数据加密与隐私保护", "管理员", "后端", "P0", "L1", "杨", "AES-GCM待接入；AI会话隔离已有", "部分", "保留", ""),
        ("FR-E03", "统一API网关", "管理员", "后端", "P0", "L2", "万", "", "已交付", "保留", ""),
        ("FR-E04", "接口文档OpenAPI", "管理员", "后端", "P0", "L2", "万", "", "已交付", "保留", ""),
        ("FR-E06", "馆藏/BALIS真实接入", "管理员", "后端", "P2", "本轮不做", "万", "真实数据到位后", "本轮不做", "保留", ""),
    ]
    for r in rows:
        ws.append(r)

    style_sheet(ws, [12, 22, 14, 12, 9, 12, 12, 34, 12, 18, 26])
    mark_rows(ws, 10, "新增", NEW_FILL)
    mark_rows(ws, 10, "待", TBD_FILL)
    mark_rows(ws, 9, "已交付", DONE_FILL)

    note = ws.cell(row=ws.max_row + 2, column=1)
    note.value = "填写说明：每人领 1 个使用者分组，在「我的理解/增删改」列写意见；标黄=待确认，标橙=本轮新增，标绿=已交付。"
    note.font = Font(italic=True, color="808080", size=10)
    out = DOCS / "第3轮-需求功能清单（按用户分类）.xlsx"
    wb.save(out)
    return out


# ---------------------------------------------------------------- 表格二
def build_permissions():
    wb = Workbook()
    ws = wb.active
    ws.title = "角色权限矩阵"
    headers = [
        "权限码/功能", "名称", "访客", "读者(学生)", "读者(教师)", "馆员(管理员)",
        "分管领导", "系统管理员", "社团负责人", "管理端补充/说明", "待确认",
    ]
    ws.append(headers)

    Y = "●"
    N = "—"
    P = "○"
    rows = [
        ("activity:view", "浏览活动", Y, Y, Y, Y, Y, Y, Y, "公开读取，匿名可读", ""),
        ("activity:signup", "报名活动", N, Y, Y, Y, N, Y, Y, "含名额/重复校验", ""),
        ("activity:create", "申办活动", N, "按需授予", "按需授予", Y, N, Y, "申请", "学生社团经授权可申办", ""),
        ("activity:manage_all", "管理全部活动", N, N, N, Y, P, Y, "限本社团", "", ""),
        ("activity:review", "审批活动+定级", N, N, N, Y, Y, Y, N, "改三级审批：提报→统筹→馆长", "三级角色映射待模板", "是"),
        ("activity:summary", "发布活动总结", N, N, N, Y, P, Y, N, "", ""),
        ("FR-A12-L", "馆长统筹审批", N, N, N, N, Y, Y, N, "新增：领导专属审批末级", "是否=系统管理员", "是"),
        ("FR-A18", "设置活动来源范围", N, N, N, Y, P, Y, N, "新增：馆内/社会", ""),
        ("FR-A17", "候补/名额释放配置", N, N, N, Y, N, Y, N, "新增：满额策略", "方案A/B待定", "是"),
        ("FR-A19", "作品征集与评选", N, "投稿", "投稿", Y, P, Y, "投稿", "新增：作品对象", "形式待定", "是"),
        ("FR-A20", "签到/签退配置", N, N, N, Y, P, Y, N, "新增：need_checkout 开关", ""),
        ("FR-A21", "取消报名", N, Y, Y, Y, N, Y, Y, "新增：名额回补", ""),
        ("drift:view", "查看漂流池", Y, Y, Y, Y, Y, Y, Y, "", ""),
        ("drift:participate", "上架/申领漂流书", N, Y, Y, Y, N, Y, Y, "", ""),
        ("drift:manage", "漂流运营管理", N, N, N, Y, P, Y, N, "", ""),
        ("book:manage", "馆藏图书管理", N, N, N, Y, P, Y, N, "", ""),
        ("FR-B01", "借阅榜单(脱敏)", Y, Y, Y, Y, Y, Y, Y, "仅聚合统计，不含个人读者号", ""),
        ("certificate:view", "查看/下载本人证书", N, Y, Y, N, N, N, N, "仅学生端；管理端不开放他人证书", "教师是否发证待定", "是"),
        ("FR-A13", "电子证书全量生成", N, "自动", "自动", "配置", N, "配置", N, "改默认发证；触发=签到(+签退)+定级", "全量vs申请人决定待确认", "是"),
        ("FR-A14-S", "证书序列号统计", N, N, N, N, Y, Y, N, "新增：领导查发证数量", ""),
        ("ai:recommend", "AI推荐", Y, Y, Y, Y, P, Y, Y, "访客走Mock", ""),
        ("ai:chat", "AI伴读对话", N, Y, Y, Y, P, Y, Y, "会话归属本人，管理员不可读", ""),
        ("system:user", "用户管理", N, N, N, Y, N, Y, N, "", ""),
        ("system:permission", "权限分配", N, N, N, N, N, Y, N, "仅系统管理员，不可下放", ""),
        ("FR-E07", "读者身份字段维护", N, N, N, Y, P, Y, N, "新增：student/teacher/other", "教师账号来源待定", "是"),
    ]
    for r in rows:
        ws.append(r)

    style_sheet(ws, [18, 20, 8, 12, 12, 14, 12, 12, 12, 38, 24])
    mark_rows(ws, 1, "FR-", NEW_FILL)
    mark_rows(ws, 11, "是", TBD_FILL)

    note = ws.cell(row=ws.max_row + 2, column=1)
    note.value = "图例：● 可操作 ｜ ○ 只读 ｜ — 无权限。标橙=管理端新增，标黄=待确认。审批人不能审批自己申办的活动。"
    note.font = Font(italic=True, color="808080", size=10)
    out = DOCS / "第3轮-角色权限矩阵（管理端补全）.xlsx"
    wb.save(out)
    return out


if __name__ == "__main__":
    for f in (build_requirements(), build_permissions()):
        print("生成:", f)
