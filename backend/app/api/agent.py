import json

from fastapi import APIRouter, Depends
from sse_starlette.sse import EventSourceResponse
from sqlalchemy import func, select

from app.database import async_session
from app.dependencies import get_current_user
from app.models.product import Product
from app.models.customer import Customer
from app.models.holding import Holding
from app.models.user import User
from app.schemas.agent import AgentChatRequest
from app.config import settings

router = APIRouter()

PRODUCT_TYPE_LABELS = {
    "stock": "股票型", "bond": "债券型", "hybrid": "混合型",
    "money_market": "货币型", "index": "指数型", "qdii": "QDII",
}


async def _rule_based_response(user_message: str) -> str:
    """Rule-based fallback when no LLM API key is configured."""
    msg = user_message.lower()

    if any(kw in msg for kw in ["持有", "买了", "持仓"]):
        for name in ["张建国", "李美华", "王志远", "陈丽萍", "刘洋", "赵敏", "黄磊", "吴静怡", "周涛", "林婉清"]:
            if name[0] in msg or name in msg or name[:2] in msg:
                async with async_session() as db:
                    query = (
                        select(Customer.name, Product.name.label("pname"), Product.type,
                               Holding.amount, Product.nav)
                        .join(Holding, Customer.id == Holding.customer_id)
                        .join(Product, Product.id == Holding.product_id)
                        .where(Customer.name.ilike(f"%{name}%"))
                        .where(Holding.status == "holding")
                    )
                    result = await db.execute(query)
                    rows = result.all()
                if rows:
                    lines = [f"**{name}** 的持仓情况：\n",
                             "| 产品名称 | 类型 | 持有金额(万元) | 最新净值 |",
                             "|---------|------|-------------|---------|"]
                    for r in rows:
                        lines.append(f"| {r.pname} | {PRODUCT_TYPE_LABELS.get(r.type, r.type)} | "
                                     f"{float(r.amount or 0):.2f} | {float(r.nav):.4f} |")
                    return "\n".join(lines)
                return f"未找到 {name} 的持仓记录。"

    if any(kw in msg for kw in ["概览", "统计", "总共", "多少"]):
        async with async_session() as db:
            total_products = (await db.execute(select(func.count(Product.id)))).scalar() or 0
            total_customers = (await db.execute(select(func.count(Customer.id)))).scalar() or 0
            total_aum = float((await db.execute(
                select(func.coalesce(func.sum(Product.current_size), 0))
            )).scalar() or 0)
        return (
            f"**业务概览：**\n\n"
            f"- 产品总数：{total_products} 只\n"
            f"- 客户总数：{total_customers} 位\n"
            f"- 管理总规模：{total_aum:.0f} 万元"
        )

    if any(kw in msg for kw in ["产品", "基金", "净值", "规模"]):
        async with async_session() as db:
            result = await db.execute(select(Product).limit(10))
            products = result.scalars().all()
        if products:
            lines = ["当前产品信息：\n",
                     "| 产品名称 | 类型 | 最新净值 | 规模(万元) | 状态 |",
                     "|---------|------|---------|----------|------|"]
            for p in products:
                status_label = {"open": "运作中", "raising": "募集中", "closed": "封闭中", "liquidated": "已清盘"}.get(p.status, p.status)
                lines.append(f"| {p.name} | {PRODUCT_TYPE_LABELS.get(p.type, p.type)} | "
                             f"{float(p.nav):.4f} | {float(p.current_size or 0):.0f} | {status_label} |")
            return "\n".join(lines)

    return (
        "您好！我是资管智能助手，可以帮您：\n\n"
        "1. **查询产品信息** — 例如「帮我查看所有债券型产品」\n"
        "2. **查询客户持仓** — 例如「张建国持有哪些产品？」\n"
        "3. **分析投资持续性** — 例如「分析张建国的投资持续性」\n"
        "4. **评估客户潜力** — 例如「评估王志远的投资潜力」\n"
        "5. **跟进建议** — 例如「给我赵敏的跟进建议」\n"
        "6. **业务数据概览** — 例如「目前总共有多少产品和客户？」\n\n"
        "请问有什么可以帮您的？"
    )


@router.post("/chat")
async def agent_chat(body: AgentChatRequest, _user: User = Depends(get_current_user)):
    async def event_generator():
        user_message = body.messages[-1].content if body.messages else ""
        messages_dict = [{"role": m.role, "content": m.content} for m in body.messages if m.content]

        response = None

        if settings.OPENAI_API_KEY:
            try:
                from app.agent.agent import create_agent_graph, build_chat_history
                from langchain_core.messages import HumanMessage

                agent = create_agent_graph()
                if agent:
                    chat_history = build_chat_history(messages_dict)

                    yield {"data": json.dumps({"type": "thinking", "content": "正在思考..."}, ensure_ascii=False)}

                    input_messages = chat_history + [HumanMessage(content=user_message)]

                    result = await agent.ainvoke(
                        {"messages": input_messages},
                    )

                    output_messages = result.get("messages", [])
                    tool_calls_found = []
                    final_content = ""

                    tool_labels = {
                        "query_products": "查询产品信息",
                        "query_customer": "搜索客户",
                        "query_customer_holdings": "查询持仓",
                        "query_product_holders": "查询产品持有人",
                        "get_business_summary": "获取业务概览",
                        "analyze_investment_continuity": "分析投资持续性",
                        "estimate_customer_potential": "评估客户潜力",
                        "suggest_follow_up_actions": "生成跟进建议",
                    }

                    for msg in output_messages:
                        msg_type = type(msg).__name__
                        if msg_type == "AIMessage" and hasattr(msg, 'tool_calls') and msg.tool_calls:
                            for tc in msg.tool_calls:
                                label = tool_labels.get(tc.get("name", ""), tc.get("name", ""))
                                tool_calls_found.append(label)
                                yield {"data": json.dumps({"type": "thinking", "content": f"正在{label}..."}, ensure_ascii=False)}
                        elif msg_type == "AIMessage" and msg.content and not (hasattr(msg, 'tool_calls') and msg.tool_calls):
                            final_content = msg.content

                    response = final_content or "抱歉，我暂时无法回答这个问题。"

            except Exception as e:
                response = f"AI 助手处理出错，已切换到规则引擎。\n\n错误信息：{str(e)[:200]}"

        if response is None:
            response = await _rule_based_response(user_message)

        chunks = [response[i:i + 30] for i in range(0, len(response), 30)]
        for chunk in chunks:
            yield {"data": json.dumps({"type": "content", "content": chunk}, ensure_ascii=False)}
        yield {"data": "[DONE]"}

    return EventSourceResponse(event_generator())
