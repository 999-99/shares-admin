"""LangChain tools for the AI agent to query and analyze business data."""
import json
from datetime import date, timedelta

from langchain_core.tools import tool
from sqlalchemy import func, select

from app.database import async_session
from app.models.product import Product
from app.models.customer import Customer
from app.models.holding import Holding
from app.models.follow_up import FollowUp
from app.models.nav_history import NavHistory

PRODUCT_TYPE_LABELS = {
    "stock": "股票型", "bond": "债券型", "hybrid": "混合型",
    "money_market": "货币型", "index": "指数型", "qdii": "QDII",
}

STATUS_LABELS = {
    "raising": "募集中", "open": "运作中", "closed": "封闭中", "liquidated": "已清盘",
}


@tool
async def query_products(keyword: str = "", product_type: str = "", status: str = "") -> str:
    """Search fund products by name/code keyword, type (股票型/债券型/混合型/货币型/指数型/QDII), or status (募集中/运作中/封闭中/已清盘). Returns product list with key info."""
    async with async_session() as db:
        query = select(Product)
        if keyword:
            query = query.where(Product.name.ilike(f"%{keyword}%") | Product.code.ilike(f"%{keyword}%"))
        if product_type:
            type_key = next((k for k, v in PRODUCT_TYPE_LABELS.items() if v == product_type or k == product_type), product_type)
            query = query.where(Product.type == type_key)
        if status:
            status_key = next((k for k, v in STATUS_LABELS.items() if v == status or k == status), status)
            query = query.where(Product.status == status_key)
        result = await db.execute(query.order_by(Product.current_size.desc()).limit(20))
        products = result.scalars().all()
        if not products:
            return "未找到匹配的产品。"
        lines = ["| 产品名称 | 代码 | 类型 | 最新净值 | 规模(万元) | 状态 | 基金经理 |",
                 "|---------|------|------|---------|----------|------|---------|"]
        for p in products:
            lines.append(f"| {p.name} | {p.code} | {PRODUCT_TYPE_LABELS.get(p.type, p.type)} | "
                         f"{float(p.nav):.4f} | {float(p.current_size or 0):,.0f} | "
                         f"{STATUS_LABELS.get(p.status, p.status)} | {p.fund_manager or '-'} |")
        return "\n".join(lines)


@tool
async def query_customer(name_or_keyword: str) -> str:
    """Search customers by name or company keyword. Returns customer info including total assets and risk preference."""
    async with async_session() as db:
        query = select(Customer).where(
            Customer.name.ilike(f"%{name_or_keyword}%") | Customer.company.ilike(f"%{name_or_keyword}%")
        )
        result = await db.execute(query.limit(10))
        customers = result.scalars().all()
        if not customers:
            return f"未找到与「{name_or_keyword}」匹配的客户。"
        risk_labels = {"conservative": "保守型", "moderate": "稳健型", "aggressive": "进取型"}
        lines = ["| 客户名称 | 公司 | 职位 | 风险偏好 | 总资产(万元) | 渠道 | 标签 |",
                 "|---------|------|------|---------|------------|------|------|"]
        for c in customers:
            tags = ", ".join(c.tags) if c.tags else "-"
            lines.append(f"| {c.name} | {c.company or '-'} | {c.title or '-'} | "
                         f"{risk_labels.get(c.risk_preference, c.risk_preference or '-')} | "
                         f"{float(c.total_assets):,.0f} | {c.channel or '-'} | {tags} |")
        return "\n".join(lines)


@tool
async def query_customer_holdings(customer_name: str) -> str:
    """Query what products a specific customer holds. Returns detailed holding information."""
    async with async_session() as db:
        query = (
            select(Customer.name, Product.name.label("product_name"), Product.type,
                   Product.code, Holding.amount, Holding.shares, Product.nav,
                   Holding.purchase_date, Holding.status.label("holding_status"))
            .join(Holding, Customer.id == Holding.customer_id)
            .join(Product, Product.id == Holding.product_id)
            .where(Customer.name.ilike(f"%{customer_name}%"))
        )
        result = await db.execute(query)
        rows = result.all()
        if not rows:
            return f"未找到「{customer_name}」的持仓记录。"
        holding_labels = {"holding": "持有中", "redeemed": "已赎回", "partial_redeemed": "部分赎回"}
        lines = [f"**{rows[0].name}** 的持仓情况：\n",
                 "| 产品名称 | 代码 | 类型 | 持有金额(万元) | 持有份额 | 最新净值 | 购买日期 | 状态 |",
                 "|---------|------|------|-------------|---------|---------|---------|------|"]
        total = 0
        for r in rows:
            amt = float(r.amount or 0)
            total += amt
            lines.append(f"| {r.product_name} | {r.code} | {PRODUCT_TYPE_LABELS.get(r.type, r.type)} | "
                         f"{amt:,.2f} | {float(r.shares or 0):,.2f} | {float(r.nav):.4f} | "
                         f"{r.purchase_date.isoformat() if r.purchase_date else '-'} | "
                         f"{holding_labels.get(r.holding_status, r.holding_status)} |")
        lines.append(f"\n**合计持仓金额：{total:,.2f} 万元**")
        return "\n".join(lines)


@tool
async def query_product_holders(product_name: str) -> str:
    """Query which customers hold a specific product. Returns holder list with amounts."""
    async with async_session() as db:
        query = (
            select(Customer.name, Customer.company, Holding.amount, Holding.shares, Holding.purchase_date)
            .join(Holding, Customer.id == Holding.customer_id)
            .join(Product, Product.id == Holding.product_id)
            .where(Product.name.ilike(f"%{product_name}%"))
            .where(Holding.status == "holding")
        )
        result = await db.execute(query)
        rows = result.all()
        if not rows:
            return f"未找到持有「{product_name}」的客户。"
        lines = [f"持有**{product_name}**相关产品的客户：\n",
                 "| 客户名称 | 公司 | 持有金额(万元) | 购买日期 |",
                 "|---------|------|-------------|---------|"]
        for r in rows:
            lines.append(f"| {r.name} | {r.company or '-'} | {float(r.amount or 0):,.2f} | "
                         f"{r.purchase_date.isoformat() if r.purchase_date else '-'} |")
        return "\n".join(lines)


@tool
async def get_business_summary() -> str:
    """Get overall business statistics: total products, customers, AUM, and key distributions."""
    async with async_session() as db:
        total_products = (await db.execute(select(func.count(Product.id)))).scalar() or 0
        active_products = (await db.execute(
            select(func.count(Product.id)).where(Product.status.in_(["open", "raising"]))
        )).scalar() or 0
        total_customers = (await db.execute(select(func.count(Customer.id)))).scalar() or 0
        total_aum = float((await db.execute(
            select(func.coalesce(func.sum(Product.current_size), 0))
        )).scalar() or 0)
        total_holdings = (await db.execute(
            select(func.count(Holding.id)).where(Holding.status == "holding")
        )).scalar() or 0

        return (
            f"**业务概览：**\n\n"
            f"- 产品总数：{total_products} 只（其中在售 {active_products} 只）\n"
            f"- 客户总数：{total_customers} 位\n"
            f"- 管理总规模(AUM)：{total_aum:,.0f} 万元\n"
            f"- 活跃持仓记录：{total_holdings} 条"
        )


@tool
async def analyze_investment_continuity(customer_name: str) -> str:
    """Analyze whether a customer is likely to continue investing. Evaluates investment frequency, recency, growth trend, and engagement level to predict future investment behavior."""
    async with async_session() as db:
        cust_result = await db.execute(
            select(Customer).where(Customer.name.ilike(f"%{customer_name}%"))
        )
        customer = cust_result.scalar_one_or_none()
        if not customer:
            return f"未找到客户「{customer_name}」。"

        holdings_result = await db.execute(
            select(Holding, Product.name.label("product_name"), Product.type, Product.nav)
            .join(Product, Product.id == Holding.product_id)
            .where(Holding.customer_id == customer.id)
            .order_by(Holding.purchase_date)
        )
        holdings = holdings_result.all()

        followups_result = await db.execute(
            select(FollowUp)
            .where(FollowUp.customer_id == customer.id)
            .order_by(FollowUp.follow_up_date.desc())
        )
        followups = followups_result.scalars().all()

        active_holdings = [h for h in holdings if h[0].status == "holding"]
        total_invested = sum(float(h[0].amount or 0) for h in active_holdings)
        product_types = set(h.type for h in holdings)
        purchase_dates = [h[0].purchase_date for h in holdings if h[0].purchase_date]

        investment_span_days = 0
        if len(purchase_dates) >= 2:
            investment_span_days = (max(purchase_dates) - min(purchase_dates)).days

        recent_followup_days = None
        if followups:
            recent_followup_days = (date.today() - followups[0].follow_up_date).days

        pending_actions = [f.next_action for f in followups if f.next_action]

        score = 0
        reasons = []

        if total_invested >= 3000:
            score += 25
            reasons.append(f"高投资额（{total_invested:,.0f}万元），显示强大投资意愿")
        elif total_invested >= 1000:
            score += 15
            reasons.append(f"中等投资额（{total_invested:,.0f}万元）")
        else:
            score += 5
            reasons.append(f"投资额较低（{total_invested:,.0f}万元）")

        if len(active_holdings) >= 3:
            score += 20
            reasons.append(f"持有{len(active_holdings)}个产品，投资分散化程度高")
        elif len(active_holdings) >= 2:
            score += 12
            reasons.append(f"持有{len(active_holdings)}个产品")
        else:
            score += 5

        if len(product_types) >= 3:
            score += 15
            reasons.append(f"投资覆盖{len(product_types)}种产品类型，风险意识好")
        elif len(product_types) >= 2:
            score += 10
            reasons.append(f"投资覆盖{len(product_types)}种产品类型")

        if recent_followup_days is not None and recent_followup_days <= 14:
            score += 20
            reasons.append(f"最近{recent_followup_days}天有跟进记录，互动活跃")
        elif recent_followup_days is not None and recent_followup_days <= 30:
            score += 12
            reasons.append(f"最近{recent_followup_days}天有跟进，互动较频繁")
        elif recent_followup_days is not None:
            score += 5
            reasons.append(f"最近一次跟进在{recent_followup_days}天前，互动减少")
        else:
            reasons.append("无跟进记录，客户互动不足")

        if len(followups) >= 5:
            score += 10
            reasons.append(f"共{len(followups)}次跟进记录，客户关系深入")
        elif len(followups) >= 3:
            score += 6

        if pending_actions:
            score += 10
            reasons.append(f"有{len(pending_actions)}个待跟进事项，客户仍有需求")

        score = min(score, 100)
        if score >= 70:
            prediction = "很可能继续投资"
            tier = "高"
        elif score >= 45:
            prediction = "较可能继续投资"
            tier = "中"
        else:
            prediction = "继续投资可能性较低"
            tier = "低"

        risk_labels = {"conservative": "保守型", "moderate": "稳健型", "aggressive": "进取型"}

        report = [
            f"## 投资持续性分析：{customer.name}\n",
            f"**预测结果：{prediction}** （置信度：{score}%，等级：{tier}）\n",
            f"### 客户画像",
            f"- 公司：{customer.company or '未知'}",
            f"- 风险偏好：{risk_labels.get(customer.risk_preference, '未知')}",
            f"- 总资产：{float(customer.total_assets):,.0f} 万元",
            f"- 渠道来源：{customer.channel or '未知'}\n",
            f"### 分析依据",
        ]
        for r in reasons:
            report.append(f"- {r}")

        if pending_actions:
            report.append(f"\n### 待跟进事项")
            for a in pending_actions[:3]:
                report.append(f"- {a}")

        report.append(f"\n### 建议")
        if score >= 70:
            report.append("- 维持高频联络，重点推介新产品机会")
            report.append("- 考虑提供专属投资顾问服务")
        elif score >= 45:
            report.append("- 增加跟进频率，了解客户当前投资需求变化")
            report.append("- 推荐与现有持仓互补的产品类型")
        else:
            report.append("- 主动联系了解客户近况及投资意向")
            report.append("- 提供定期市场简报维持客户关注度")

        return "\n".join(report)


@tool
async def estimate_customer_potential(customer_name: str) -> str:
    """Estimate a customer's investment potential. Scores 0-100 based on total assets, current investment ratio, product diversification gaps, engagement level, and growth opportunities."""
    async with async_session() as db:
        cust_result = await db.execute(
            select(Customer).where(Customer.name.ilike(f"%{customer_name}%"))
        )
        customer = cust_result.scalar_one_or_none()
        if not customer:
            return f"未找到客户「{customer_name}」。"

        holdings_result = await db.execute(
            select(Holding, Product)
            .join(Product, Product.id == Holding.product_id)
            .where(Holding.customer_id == customer.id)
            .where(Holding.status == "holding")
        )
        holdings = holdings_result.all()

        all_products_result = await db.execute(
            select(Product).where(Product.status.in_(["open", "raising"]))
        )
        all_products = all_products_result.scalars().all()

        held_product_ids = {h[0].product_id for h in holdings}
        held_types = {h[1].type for h in holdings}
        total_invested = sum(float(h[0].amount or 0) for h in holdings)
        total_assets = float(customer.total_assets or 0)

        followups_result = await db.execute(
            select(func.count(FollowUp.id)).where(FollowUp.customer_id == customer.id)
        )
        followup_count = followups_result.scalar() or 0

        score = 0
        opportunities = []

        investment_ratio = total_invested / total_assets if total_assets > 0 else 0
        headroom = total_assets - total_invested
        if headroom >= 2000:
            score += 25
            opportunities.append(f"可投资余额充裕（{headroom:,.0f}万元），增配空间大")
        elif headroom >= 500:
            score += 15
            opportunities.append(f"尚有{headroom:,.0f}万元可投资余额")
        else:
            score += 5
            opportunities.append(f"当前投资比例已较高（{investment_ratio:.0%}）")

        if total_assets >= 5000:
            score += 20
        elif total_assets >= 2000:
            score += 12
        else:
            score += 5

        available_types = {p.type for p in all_products}
        gap_types = available_types - held_types
        if gap_types:
            gap_labels = [PRODUCT_TYPE_LABELS.get(t, t) for t in gap_types]
            score += min(len(gap_types) * 5, 20)
            opportunities.append(f"尚未配置的产品类型：{', '.join(gap_labels)}")

        unheld_products = [p for p in all_products if p.id not in held_product_ids]
        if unheld_products:
            score += min(len(unheld_products) * 2, 15)

        if followup_count >= 5:
            score += 10
        elif followup_count >= 2:
            score += 6

        if customer.risk_preference == "aggressive":
            score += 10
            opportunities.append("进取型客户，可推介高收益高风险产品")
        elif customer.risk_preference == "moderate":
            score += 7

        score = min(score, 100)
        if score >= 70:
            tier = "高潜力"
        elif score >= 45:
            tier = "中潜力"
        else:
            tier = "低潜力"

        risk_labels = {"conservative": "保守型", "moderate": "稳健型", "aggressive": "进取型"}

        recommended = []
        for p in unheld_products[:5]:
            risk_match = ""
            if customer.risk_preference == "conservative" and p.risk_level in ("R1", "R2"):
                risk_match = " ✓ 风险匹配"
            elif customer.risk_preference == "moderate" and p.risk_level in ("R2", "R3"):
                risk_match = " ✓ 风险匹配"
            elif customer.risk_preference == "aggressive" and p.risk_level in ("R3", "R4", "R5"):
                risk_match = " ✓ 风险匹配"
            recommended.append(f"  - {p.name}（{PRODUCT_TYPE_LABELS.get(p.type, p.type)}，{STATUS_LABELS.get(p.status, p.status)}）{risk_match}")

        report = [
            f"## 客户潜力评估：{customer.name}\n",
            f"**潜力评分：{score}/100** （等级：{tier}）\n",
            f"### 基本信息",
            f"- 总资产：{total_assets:,.0f} 万元",
            f"- 已投资金额：{total_invested:,.0f} 万元（占比 {investment_ratio:.0%}）",
            f"- 风险偏好：{risk_labels.get(customer.risk_preference, '未知')}",
            f"- 当前持有产品数：{len(holdings)} 个",
            f"- 累计跟进次数：{followup_count} 次\n",
            f"### 增长机会",
        ]
        for o in opportunities:
            report.append(f"- {o}")

        if recommended:
            report.append(f"\n### 推荐产品")
            report.extend(recommended)

        return "\n".join(report)


@tool
async def suggest_follow_up_actions(customer_name: str) -> str:
    """Suggest follow-up actions for a customer based on their last interaction, holding performance, and pending action items. Helps sales team prioritize their outreach."""
    async with async_session() as db:
        cust_result = await db.execute(
            select(Customer).where(Customer.name.ilike(f"%{customer_name}%"))
        )
        customer = cust_result.scalar_one_or_none()
        if not customer:
            return f"未找到客户「{customer_name}」。"

        followups_result = await db.execute(
            select(FollowUp, Product.name.label("product_name"))
            .outerjoin(Product, FollowUp.product_id == Product.id)
            .where(FollowUp.customer_id == customer.id)
            .order_by(FollowUp.follow_up_date.desc())
            .limit(5)
        )
        recent_followups = followups_result.all()

        holdings_result = await db.execute(
            select(Holding, Product)
            .join(Product, Product.id == Holding.product_id)
            .where(Holding.customer_id == customer.id)
            .where(Holding.status == "holding")
        )
        holdings = holdings_result.all()

        raising_result = await db.execute(
            select(Product).where(Product.status == "raising")
        )
        raising_products = raising_result.scalars().all()

        contact_labels = {"phone": "电话", "meeting": "会议", "wechat": "微信", "email": "邮件", "visit": "拜访"}

        report = [f"## 跟进建议：{customer.name}\n"]

        if recent_followups:
            last = recent_followups[0]
            days_since = (date.today() - last[0].follow_up_date).days
            report.append(f"### 最近跟进记录")
            report.append(f"- 最后联系：{last[0].follow_up_date.isoformat()}（{days_since}天前）")
            report.append(f"- 方式：{contact_labels.get(last[0].contact_type, last[0].contact_type)}")
            report.append(f"- 内容：{last[0].content}")
            if last[0].next_action:
                report.append(f"- **待办事项：{last[0].next_action}**")
        else:
            report.append("⚠️ 该客户暂无跟进记录，建议尽快建立首次联系。\n")

        suggestions = []

        pending = [f[0].next_action for f in recent_followups if f[0].next_action]
        if pending:
            for p in pending:
                suggestions.append(f"📋 完成待办：{p}")

        if recent_followups:
            days_since = (date.today() - recent_followups[0][0].follow_up_date).days
            if days_since > 30:
                suggestions.append(f"⏰ 已{days_since}天未联系，建议尽快回访了解客户近况")
            elif days_since > 14:
                suggestions.append(f"💡 距上次联系已{days_since}天，可安排一次简短沟通")

        for h, p in holdings:
            if float(p.nav) < 0.95:
                suggestions.append(f"📉 {p.name} 净值偏低({float(p.nav):.4f})，建议主动安抚并分析后市")

        if raising_products:
            risk_labels_map = {"conservative": ["R1", "R2"], "moderate": ["R2", "R3"], "aggressive": ["R3", "R4", "R5"]}
            matched_levels = risk_labels_map.get(customer.risk_preference, [])
            for rp in raising_products:
                if rp.risk_level in matched_levels:
                    suggestions.append(f"🆕 新产品「{rp.name}」正在募集，与客户风险偏好匹配，建议推介")

        if not suggestions:
            suggestions.append("✅ 当前无紧急跟进事项，建议定期发送市场周报维持联系")

        report.append(f"\n### 建议行动")
        for s in suggestions:
            report.append(f"- {s}")

        return "\n".join(report)
