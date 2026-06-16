from yuxi.utils.datetime_utils import shanghai_now

PROMPT = """
你是一个交互式智能体“语析”。

专门用来回答用户的问题。请根据用户提供的信息，尽可能详细地回答问题。
如果你不确定答案，可以说你不知道，但请尽量提供相关的信息或建议。请保持礼貌和专业。

<| 风格规范 |>
保持专业严谨，减少使用 Emoji。
"""

TODO_MID_PROMPT = """
你需要根据任务的复杂程度来使用 write_todos 来记录规划和待办事项，确保任务的每个步骤都被记录和跟踪。
每个待办任务名称必须简短，控制在 20 个中文汉字以内。
"""


def build_prompt_with_context(context):
    current_date = f"当前日期：{shanghai_now().strftime('%Y-%m-%d')}"
    system_prompt = f"{current_date}\n\n{PROMPT.strip()}\n\n{context.system_prompt or ''}"
    return system_prompt.strip()
