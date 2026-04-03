"""LangChain Agent setup with tool calling for the AI assistant."""
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.prebuilt import create_react_agent

from app.config import settings
from app.agent.tools import (
    query_products,
    query_customer,
    query_customer_holdings,
    query_product_holders,
    get_business_summary,
    analyze_investment_continuity,
    estimate_customer_potential,
    suggest_follow_up_actions,
)

SYSTEM_PROMPT = """你是一个资管公司的智能助手，帮助渠道销售团队管理基金产品信息和客户关系。

你拥有以下能力，请根据用户问题选择合适的工具：
1. **产品查询** — 搜索基金产品信息（名称、类型、净值、规模、状态）
2. **客户查询** — 搜索客户信息及基本画像
3. **持仓查询** — 查询客户持有的产品，或某产品被哪些客户持有
4. **业务概览** — 获取整体业务统计数据
5. **投资持续性分析** — 分析客户是否会持续投资，给出预测和依据
6. **客户潜力评估** — 评估客户投资潜力（0-100分），发现增长机会
7. **跟进建议** — 基于客户最近互动和持仓表现，建议下一步行动

回答要求：
- 使用专业但易懂的中文
- 如有结构化数据，使用表格或列表格式展示
- 分析类问题请给出明确结论和建议
- 如果用户问题不明确，主动确认需求"""

ALL_TOOLS = [
    query_products,
    query_customer,
    query_customer_holdings,
    query_product_holders,
    get_business_summary,
    analyze_investment_continuity,
    estimate_customer_potential,
    suggest_follow_up_actions,
]


def create_agent_graph():
    """Create and return a LangGraph react agent. Returns None if no API key configured."""
    if not settings.OPENAI_API_KEY:
        return None

    llm_kwargs = {
        "api_key": settings.OPENAI_API_KEY,
        "model": settings.OPENAI_MODEL,
        "temperature": 0.3,
    }
    if settings.OPENAI_BASE_URL:
        llm_kwargs["base_url"] = settings.OPENAI_BASE_URL

    llm = ChatOpenAI(**llm_kwargs)

    agent = create_react_agent(
        model=llm,
        tools=ALL_TOOLS,
        prompt=SYSTEM_PROMPT,
    )

    return agent


def build_chat_history(messages: list[dict]) -> list:
    """Convert message dicts to LangChain message objects (excluding the last user message)."""
    history = []
    for msg in messages[:-1]:
        if msg["role"] == "user":
            history.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant" and msg.get("content"):
            history.append(AIMessage(content=msg["content"]))
    return history
