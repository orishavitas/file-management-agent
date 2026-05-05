from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from loguru import logger

from src.auditor.sop_validator import Violation


BOARD_ID = "18408420731"
GROUP_ID = "group_mm2d18h7"
AGENT_ROLE_COLUMN = "text_mm2cmqtw"
REPO_COLUMN = "text_mm2cwhna"
TASK_COLUMN = "long_text_mm2c6k5q"
STATUS_COLUMN = "status"

SearchFunc = Callable[..., Any]
CreateItemFunc = Callable[..., Any]

mcp__claude_ai_monday_com__search: SearchFunc | None = None
mcp__claude_ai_monday_com__create_item: CreateItemFunc | None = None


@dataclass
class MondayPostResult:
    created: int
    skipped: int


class MondayReporter:
    """Post SOP audit errors to Monday through injected MCP callables."""

    def __init__(
        self,
        search: SearchFunc | None = None,
        create_item: CreateItemFunc | None = None,
        board_id: str = BOARD_ID,
        group_id: str = GROUP_ID,
    ) -> None:
        self.search = search
        self.create_item = create_item
        self.board_id = board_id
        self.group_id = group_id

    def post_violations(self, violations: list[Violation]) -> MondayPostResult:
        self._require_mcp_calls()
        created = 0
        skipped = 0

        for violation in violations:
            if violation.severity != "error":
                continue

            payload = self.build_item_payload(violation)
            if self._existing_item_found(violation):
                skipped += 1
                logger.info(f"Skipping existing Monday SOP item for {violation.path}")
                continue

            create_item = self.create_item
            assert create_item is not None
            create_item(**payload)
            created += 1

        return MondayPostResult(created=created, skipped=skipped)

    def build_item_payload(self, violation: Violation) -> dict[str, Any]:
        name = self.item_name(violation)
        task_text = f"{violation.message}\n\nPath: {violation.path}"
        return {
            "board_id": self.board_id,
            "group_id": self.group_id,
            "item_name": name,
            "column_values": {
                AGENT_ROLE_COLUMN: "sop-validator",
                REPO_COLUMN: "file-management-agent",
                TASK_COLUMN: task_text,
                STATUS_COLUMN: "Active",
            },
        }

    def item_name(self, violation: Violation) -> str:
        short_message = violation.message.strip().splitlines()[0]
        return f"[SOP] {violation.product}: {violation.rule} - {short_message}"

    def _existing_item_found(self, violation: Violation) -> bool:
        assert self.search is not None
        query = f"[SOP] {violation.product}: {violation.rule} {violation.path}"
        result = self.search(query=query)
        return _contains_path(result, violation.path)

    def _require_mcp_calls(self) -> None:
        if self.search is None or self.create_item is None:
            raise RuntimeError(
                "Monday MCP search/create_item callables are required to post SOP violations."
            )


def _contains_path(result: Any, path: str) -> bool:
    if result is None:
        return False
    if isinstance(result, str):
        return path in result
    if isinstance(result, dict):
        return any(_contains_path(value, path) for value in result.values())
    if isinstance(result, list | tuple | set):
        return any(_contains_path(value, path) for value in result)
    return False


def default_monday_reporter() -> MondayReporter:
    return MondayReporter(
        search=mcp__claude_ai_monday_com__search,
        create_item=mcp__claude_ai_monday_com__create_item,
    )
