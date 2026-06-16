from __future__ import annotations

import importlib
from dataclasses import dataclass, field


def _load_context_module():
    return importlib.import_module("yuxi.agents.context")


context_module = _load_context_module()
BaseContext = context_module.BaseContext
filter_config_by_role = context_module.filter_config_by_role


@dataclass(kw_only=True)
class ChatBotContext(BaseContext):
    subagents: list[str] | None = field(default=None, metadata={"kind": "subagents"})


@dataclass
class SuperAdminOnlyContext(BaseContext):
    secret_setting: str = field(default="hidden", metadata={"name": "Secret", "auth": "superadmin"})


def test_get_configurable_items_filters_admin_fields_for_user():
    items = BaseContext.get_configurable_items(user_role="user")

    assert "system_prompt" in items
    assert "summary_threshold" not in items
    assert "summary_keep_messages" not in items
    assert "summary_prompt" not in items
    assert "summary_tool_result_token_limit" not in items
    assert "max_execution_steps" not in items


def test_get_configurable_items_allows_admin_and_superadmin_fields():
    admin_items = BaseContext.get_configurable_items(user_role="admin")
    superadmin_items = SuperAdminOnlyContext.get_configurable_items(user_role="superadmin")

    assert "summary_threshold" in admin_items
    assert "summary_keep_messages" in admin_items
    assert "summary_prompt" in admin_items
    assert "summary_tool_result_token_limit" in admin_items
    assert "max_execution_steps" in admin_items
    assert "secret_setting" in superadmin_items


def test_filter_config_by_role_removes_unauthorized_context_values():
    config_json = {
        "context": {
            "system_prompt": "visible",
            "summary_threshold": 10,
            "summary_keep_messages": 8,
            "summary_prompt": "custom summary",
            "summary_tool_result_token_limit": 500,
            "max_execution_steps": 50,
            "secret_setting": "nope",
        },
        "other": {"keep": True},
    }

    filtered = filter_config_by_role(config_json, "user", context_schema=SuperAdminOnlyContext)

    assert filtered == {"context": {"system_prompt": "visible"}, "other": {"keep": True}}
    assert config_json["context"]["summary_threshold"] == 10


def test_filter_config_by_role_keeps_admin_context_values_for_admin():
    filtered = filter_config_by_role(
        {
            "context": {
                "summary_threshold": 10,
                "summary_keep_messages": 8,
                "summary_prompt": "custom summary",
                "summary_tool_result_token_limit": 500,
                "max_execution_steps": 50,
                "secret_setting": "nope",
            }
        },
        "admin",
        context_schema=SuperAdminOnlyContext,
    )

    assert filtered == {
        "context": {
            "summary_threshold": 10,
            "summary_keep_messages": 8,
            "summary_prompt": "custom summary",
            "summary_tool_result_token_limit": 500,
            "max_execution_steps": 50,
        }
    }
