from uagents import Agent, Context
from pydantic import BaseModel, Field
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

qa_agent = Agent(name="gemini_ai_agent", seed="Agent@12345!!", port=8000, endpoint=["http://localhost:8000/submit"])

class AIRequest(BaseModel):
    question: str = Field(
        description="The question that the user wants to have an answer for."
    )

class AIResponse(BaseModel):
    answer: str = Field(
        description="The answer from AI agent to the user."
    )

PROMPT_TEMPLATE = """
Answer the following question:
{question}
"""

@qa_agent.on_event("startup")
async def introduce_agent(ctx: Context):
    ctx.logger.info(f"Hello, my name is {ctx.agent.name} at {ctx.agent.address}")


def query_agent(prompt: str):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text

@qa_agent.on_message(model=AIRequest, replies=AIResponse)
async def answer_question(ctx:Context, sender: str, msg: AIRequest):
    ctx.logger.info(f"Received question from {sender}: {msg.question}")
    prompt = PROMPT_TEMPLATE.format(question=msg.question)
    response = query_agent(prompt)
    ctx.logger.info(f"Response: {response}")
    await ctx.send(
        sender, AIResponse(answer=response)
    )

if __name__ == "__main__":
    qa_agent.run()