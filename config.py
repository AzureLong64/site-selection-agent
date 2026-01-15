import os

# === API 配置 ===
API_KEY = ""
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL_NAME = "deepseek-v3.2"  # 或者 deepseek-r1

# === 数据库 Schema 定义 ===
DB_SCHEMA = {
    # === 核心前置字段 ===
    "industry": "核心字段：用户所属行业类型 (如食品、电子、物流、生物医药、机械制造等)",
    
    # === 基础信息 ===
    "target_location": "目标区域名称 (商圈、行政区、街道或具体地标)",
    "property_type": "载体类型 (厂房 / 研发办公 / 仓库)",
    "transaction_type": "交易类型 (出租 / 出售)",

    # === 面积与价格 ===
    "min_area": "最小需求面积 (平方米)",
    "max_area": "最大需求面积 (平方米)",
    "min_floor_area": "单层面积要求 (平方米)",
    "min_price": "预算价格下限 (数字)",
    "max_price": "预算价格上限 (数字)",

    # === 建筑硬指标 ===
    "min_height": "最低层高要求 (米)",
    "min_floor_load": "地面承重要求 (吨/平方米)",
    "structure_type": "建筑结构偏好 (钢结构 / 砖混 / 框架)",
    "min_span": "最小跨度要求 (米)",
    "min_column_spacing": "最小柱距要求 (米)",
    "fire_rating": "消防等级要求 (甲类 / 乙类 / 丙类)",

    # === 电力与能源 (挖掘重点) ===
    "min_power_capacity": "现配电需求 (KVA)",
    "max_power_capacity": "园区最大可扩容电量 (KVA)",
    "has_sewage_treatment": "是否需要排污/污水处理/环保指标 (Boolean: True/False)",
    "has_steam": "是否需要蒸汽供应 (Boolean: True/False)",
    "has_gas": "是否需要天然气 (Boolean: True/False)",

    # === 物流与交通 ===
    "has_loading_dock": "是否需要月台/卸货平台 (Boolean: True/False)",
    "truck_access_type": "大车通行能力 (如: '17.5米大车' 或 '集装箱车')",
    "unload_way": "卸货方式偏好 (如: 双面卸货 / 升降平台)",

    # === 电梯与楼层 ===
    "has_freight_elevator": "是否需要货梯 (Boolean: True/False)",
    "min_elevator_load": "货梯载重要求 (吨)",
    "floor_preference": "楼层偏好 (如: 底层 / 一楼 / 顶楼 / 独栋)",

    # === 办公及其他配套 ===
    "has_crown_block": "是否需要天车/行车/也就是吊车 (Boolean: True/False)",
    "office_ratio": "办公区域比例或得房率要求",
    "decoration_level": "装修程度 (毛坯 / 简装 / 精装)"
}
