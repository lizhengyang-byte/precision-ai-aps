"""受控业务错误：服务层与 AI/MCP 工具共用语义，不把异常细节当业务结果。"""


class BusinessRuleError(ValueError):
    """违反生产状态、数量、顺序或权限等业务约束。"""

    def __init__(self, message: str, status_code: int = 409) -> None:
        super().__init__(message)
        self.status_code = status_code
