"""Constants for the 星途 EXEED integration."""
from __future__ import annotations

from datetime import timedelta

DOMAIN = "exeed"

# --- 云端服务（App 级公开常量，非用户凭据） ---------------------------------
EAPP_BASE = "https://eapp-gw.lionaitech.com"
EAPP_APPID = "202366703028179524"
EAPP_SECRET = "1mpb8hw1598ml5ppdy6f7kyyq962rghqynagckzbda6b15sm4oyijn8kedc1ia1x"

TSP_BASE = "https://cloudrivechery.mychery.com"
TSP_APPID = "400253366666659811"
TSP_SECRET = "92cfinwzkh32wal1m2dca4d7dn8rkndyqq6t827repoiui4k2ggmgorjbgf5oufh"
TSP_VERSION = "0100"
TSP_BRAND = "exceed-star"

PATH_VEH_LIST = "/user/app/user/v1/veh/list"
PATH_VEH_DETAILS = "/user/app/user/v1/veh/details"
PATH_INFO = "/user/app/user/v1/info"
PATH_SDK_REFRESH = "/user/app/user/v1/sdk/refreshToken"
PATH_RENEWAL = "/user/app/user/v1/renewalToken"
PATH_TSP_STATUS = "/eAppData/vehicleRealtimeData/getVehicleConditionData"

# UAA 短信登录（宿主已确认可达，接口结构仍在验证中）
UAA_BASE = "https://app-lioncloud.mychery.com"
PATH_SMS = "/uaas/login/createVerificationCodeBySdk"
PATH_LOGIN = "/uaas/login/v2/login"
PATH_CHECK_CODE = "/uaas/login/v2/checkCode"

DEFAULT_UPDATE_INTERVAL = 60
MIN_UPDATE_INTERVAL = 30

CONF_MOBILE = "mobile"
CONF_CODE = "code"
CONF_EAPP_TOKEN = "eapp_token"
CONF_VIN = "vin"
CONF_UPDATE_INTERVAL = "update_interval"
CONF_AMAP_KEY = "amap_key"
CONF_ADDRESS_LEVEL = "address_level"
ADDRESS_FULL = "full"
ADDRESS_DISTRICT = "district"
ADDRESS_CITY = "city"
DEFAULT_ADDRESS_LEVEL = ADDRESS_FULL

ATTR_RAW_VALUE = "raw_value"
ATTR_CONFIRMED = "semantics_confirmed"
