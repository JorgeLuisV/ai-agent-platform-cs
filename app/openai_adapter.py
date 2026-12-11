"""SDK-specific translation. The agent owns its model port."""

from openai import APIError, APITimeoutError, OpenAI

from app.agent import (
    TOOL_NAME,
    TOOL_PARAMETERS,
    AgentError,
    Message,
    ModelReply,
    ProviderTimeout,
    ToolCall,
)


def sdk_message(message: Message) -> dict:
    result = {"role": message.role, "content": message.content}
    if message.calls:
        result["tool_calls"] = [
            {
                "id": call.id,
                "type": "function",
                "function": {"name": call.name, "arguments": call.arguments},
            }
            for call in message.calls
        ]
    if message.call_id:
        result["tool_call_id"] = message.call_id
    return result


class OpenAIModel:
    def __init__(self, client: OpenAI, model: str, reasoning_effort: str | None = None):
        self.client = client
        self.model = model
        self.reasoning_effort = reasoning_effort

    def complete(self, messages: tuple[Message, ...]) -> ModelReply:
        # Luna requires non-reasoning mode for Chat Completions tool calls.
        effort = self.reasoning_effort
        if effort is None and self.model == "gpt-6-luna":
            effort = "none"
        options = {"reasoning_effort": effort} if effort is not None else {}
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[sdk_message(message) for message in messages],
                tools=[
                    {
                        "type": "function",
                        "function": {
                            "name": TOOL_NAME,
                            "description": "Look up fictitious demo product stock.",
                            "strict": True,
                            "parameters": TOOL_PARAMETERS,
                        },
                    }
                ],
                max_completion_tokens=512,
                **options,
            )
        except APITimeoutError:
            raise ProviderTimeout("Chat provider timed out.") from None
        except APIError:
            raise AgentError("Chat provider failed.") from None
        try:
            choice = response.choices[0]
            if choice.finish_reason not in {"stop", "tool_calls"}:
                raise ValueError("Incomplete completion")
            message = choice.message
            if message.refusal:
                raise ValueError("Provider refusal")
            if message.content is not None and not isinstance(message.content, str):
                raise ValueError("Invalid content type")
            if message.tool_calls is not None and not isinstance(
                message.tool_calls, list
            ):
                raise ValueError("Invalid tool list")
            calls = []
            for call in message.tool_calls or ():
                if call.type != "function":
                    raise ValueError("Unsupported tool")
                if not all(
                    isinstance(value, str)
                    for value in (
                        call.id,
                        call.function.name,
                        call.function.arguments,
                    )
                ):
                    raise ValueError("Invalid function field type")
                calls.append(
                    ToolCall(
                        call.id,
                        call.function.name,
                        call.function.arguments,
                    )
                )
            return ModelReply(message.content or "", tuple(calls))
        except (AttributeError, IndexError, TypeError, ValueError):
            raise AgentError("Invalid model response.") from None
