import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from app.prompts import SYSTEM_PROMPT
from app.tools import get_latest_github_repos, get_interview_availability

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
)
MODEL_NAME = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "octocat")

AGENT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_latest_github_repos",
            "description": "Fetch the candidate's latest public GitHub projects live.",
            "parameters": {
                "type": "object",
                "properties": {
                    "username": {"type": "string", "description": "GitHub username"}
                },
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_interview_availability",
            "description": "Check available interview slots when a recruiter wants to schedule a call.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

def get_twin_response(question: str, context_chunks: list[str], recruiter_name: str = "Recruiter") -> str:
    context_text = "\n\n---\n\n".join(context_chunks)
    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\nMy GitHub username is: {GITHUB_USERNAME}."},
        {"role": "user", "content": f"Resume Context:\n{context_text}\n\nRecruiter ({recruiter_name}) asks: {question}"}
    ]

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.3,
            messages=messages,
            tools=AGENT_TOOLS,
            tool_choice="auto"
        )
        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for tool_call in msg.tool_calls:
                fn_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments or "{}")

                if fn_name == "get_latest_github_repos":
                    result = get_latest_github_repos(args.get("username", GITHUB_USERNAME))
                elif fn_name == "get_interview_availability":
                    result = get_interview_availability()
                else:
                    result = "Tool not found."

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            final_resp = client.chat.completions.create(
                model=MODEL_NAME,
                temperature=0.3,
                messages=messages
            )
            return final_resp.choices[0].message.content

        return msg.content
    except Exception as e:
        print(f"Agent Error: {e}")
        return "Sorry, my AI Twin hit a small snag. Please try again!"