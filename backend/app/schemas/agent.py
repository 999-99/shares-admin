from pydantic import BaseModel


class AgentMessageInput(BaseModel):
    role: str
    content: str


class AgentChatRequest(BaseModel):
    messages: list[AgentMessageInput]
