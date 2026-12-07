"""Token lifecycle helpers for 星途 EXEED.

两条凭据：
  eApp token  —— 账号级 JWT，有效期约 2 年；目前只能由 App 登录取得。
  sdk_token   —— NTSP access_token，则由 eApp token 换取，短期有效，可自动续。
"""
from __future__ import annotations

import logging
import time
from typing import Any

from .api import ExeedApi, ExeedError, jwt_exp
from .const import PATH_RENEWAL

_LOGGER = logging.getLogger(__name__)

KEEPALIVE_INTERVAL = 6 * 3600  # 每 6 小时尝试一次会话保活
WARN_DAYS_LEFT = 7  # 星途 eApp token 实测只有约 30 天


def token_info(token: str) -> dict[str, Any]:
    """Return expiry information for the eApp token (no verification)."""
    exp = jwt_exp(token)
    if not exp:
        return {"exp": None, "days_left": None, "valid": None}
    left = exp - time.time()
    return {
        "exp": exp,
        "days_left": round(left / 86400, 1),
        "valid": left > 0,
    }


def needs_warning(info: dict[str, Any]) -> bool:
    days = info.get("days_left")
    return isinstance(days, (int, float)) and days <= WARN_DAYS_LEFT


async def keepalive(api: ExeedApi) -> bool:
    """Ask the gateway to touch the session (best effort, never raises)."""
    try:
        await api.eapp_call(PATH_RENEWAL, {})
        return True
    except ExeedError as err:
        _LOGGER.debug("renewalToken failed: %s", err)
        return False
