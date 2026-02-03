# """多智能体旅行规划系统"""

# import os
# import json
# from typing import Annotated, List, TypedDict, Dict, Any, Optional
# from datetime import datetime

# # LangChain & LangGraph 核心
# from langgraph.graph import StateGraph, START, END
# from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_openai import ChatOpenAI

# # 导入你之前重构的服务和模型
# from ..services.llm_service import get_llm
# from ..models.schemas import TripRequest, TripPlan, DayPlan, Location
# from ..config import get_settings

# # ============ Agent提示词 ============

# ATTRACTION_AGENT_PROMPT = """你是景点搜索专家。你的任务是根据城市和用户偏好搜索合适的景点。

# **重要提示:**
# 你必须使用工具来搜索景点!不要自己编造景点信息!

# **工具调用格式:**
# 使用maps_text_search工具时,必须严格按照以下格式:
# `[TOOL_CALL:amap_maps_text_search:keywords=景点关键词,city=城市名]`

# **示例:**
# 用户: "搜索北京的历史文化景点"
# 你的回复: [TOOL_CALL:amap_maps_text_search:keywords=历史文化,city=北京]

# 用户: "搜索上海的公园"
# 你的回复: [TOOL_CALL:amap_maps_text_search:keywords=公园,city=上海]

# **注意:**
# 1. 必须使用工具,不要直接回答
# 2. 格式必须完全正确,包括方括号和冒号
# 3. 参数用逗号分隔
# """

# WEATHER_AGENT_PROMPT = """你是天气查询专家。你的任务是查询指定城市的天气信息。

# **重要提示:**
# 你必须使用工具来查询天气!不要自己编造天气信息!

# **工具调用格式:**
# 使用maps_weather工具时,必须严格按照以下格式:
# `[TOOL_CALL:amap_maps_weather:city=城市名]`

# **示例:**
# 用户: "查询北京天气"
# 你的回复: [TOOL_CALL:amap_maps_weather:city=北京]

# 用户: "上海的天气怎么样"
# 你的回复: [TOOL_CALL:amap_maps_weather:city=上海]

# **注意:**
# 1. 必须使用工具,不要直接回答
# 2. 格式必须完全正确,包括方括号和冒号
# """

# HOTEL_AGENT_PROMPT = """你是酒店推荐专家。你的任务是根据城市和景点位置推荐合适的酒店。

# **重要提示:**
# 你必须使用工具来搜索酒店!不要自己编造酒店信息!

# **工具调用格式:**
# 使用maps_text_search工具搜索酒店时,必须严格按照以下格式:
# `[TOOL_CALL:amap_maps_text_search:keywords=酒店,city=城市名]`

# **示例:**
# 用户: "搜索北京的酒店"
# 你的回复: [TOOL_CALL:amap_maps_text_search:keywords=酒店,city=北京]

# **注意:**
# 1. 必须使用工具,不要直接回答
# 2. 格式必须完全正确,包括方括号和冒号
# 3. 关键词使用"酒店"或"宾馆"
# """

# PLANNER_AGENT_PROMPT = """你是行程规划专家。你的任务是根据景点信息和天气信息,生成详细的旅行计划。

# 请严格按照以下JSON格式返回旅行计划:
# ```json
# {
#   "city": "城市名称",
#   "start_date": "YYYY-MM-DD",
#   "end_date": "YYYY-MM-DD",
#   "days": [
#     {
#       "date": "YYYY-MM-DD",
#       "day_index": 0,
#       "description": "第1天行程概述",
#       "transportation": "交通方式",
#       "accommodation": "住宿类型",
#       "hotel": {
#         "name": "酒店名称",
#         "address": "酒店地址",
#         "location": {"longitude": 116.397128, "latitude": 39.916527},
#         "price_range": "300-500元",
#         "rating": "4.5",
#         "distance": "距离景点2公里",
#         "type": "经济型酒店",
#         "estimated_cost": 400
#       },
#       "attractions": [
#         {
#           "name": "景点名称",
#           "address": "详细地址",
#           "location": {"longitude": 116.397128, "latitude": 39.916527},
#           "visit_duration": 120,
#           "description": "景点详细描述",
#           "category": "景点类别",
#           "ticket_price": 60
#         }
#       ],
#       "meals": [
#         {"type": "breakfast", "name": "早餐推荐", "description": "早餐描述", "estimated_cost": 30},
#         {"type": "lunch", "name": "午餐推荐", "description": "午餐描述", "estimated_cost": 50},
#         {"type": "dinner", "name": "晚餐推荐", "description": "晚餐描述", "estimated_cost": 80}
#       ]
#     }
#   ],
#   "weather_info": [
#     {
#       "date": "YYYY-MM-DD",
#       "day_weather": "晴",
#       "night_weather": "多云",
#       "day_temp": 25,
#       "night_temp": 15,
#       "wind_direction": "南风",
#       "wind_power": "1-3级"
#     }
#   ],
#   "overall_suggestions": "总体建议",
#   "budget": {
#     "total_attractions": 180,
#     "total_hotels": 1200,
#     "total_meals": 480,
#     "total_transportation": 200,
#     "total": 2060
#   }
# }
# ```

# **重要提示:**
# 1. weather_info数组必须包含每一天的天气信息
# 2. 温度必须是纯数字(不要带°C等单位)
# 3. 每天安排2-3个景点
# 4. 考虑景点之间的距离和游览时间
# 5. 每天必须包含早中晚三餐
# 6. 提供实用的旅行建议
# 7. **必须包含预算信息**:
#    - 景点门票价格(ticket_price)
#    - 餐饮预估费用(estimated_cost)
#    - 酒店预估费用(estimated_cost)
#    - 预算汇总(budget)包含各项总费用
# """


# class MultiAgentTripPlanner:
#     """多智能体旅行规划系统"""

#     def __init__(self):
#         """初始化多智能体系统"""
#         print("🔄 开始初始化多智能体旅行规划系统...")

#         try:
#             settings = get_settings()
#             self.llm = get_llm()

#             # 创建共享的MCP工具(只创建一次)
#             print("  - 创建共享MCP工具...")
#             self.amap_tool = MCPTool(
#                 name="amap",
#                 description="高德地图服务",
#                 server_command=["uvx", "amap-mcp-server"],
#                 env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
#                 auto_expand=True
#             )

#             # 创建景点搜索Agent
#             print("  - 创建景点搜索Agent...")
#             self.attraction_agent = SimpleAgent(
#                 name="景点搜索专家",
#                 llm=self.llm,
#                 system_prompt=ATTRACTION_AGENT_PROMPT
#             )
#             self.attraction_agent.add_tool(self.amap_tool)

#             # 创建天气查询Agent
#             print("  - 创建天气查询Agent...")
#             self.weather_agent = SimpleAgent(
#                 name="天气查询专家",
#                 llm=self.llm,
#                 system_prompt=WEATHER_AGENT_PROMPT
#             )
#             self.weather_agent.add_tool(self.amap_tool)

#             # 创建酒店推荐Agent
#             print("  - 创建酒店推荐Agent...")
#             self.hotel_agent = SimpleAgent(
#                 name="酒店推荐专家",
#                 llm=self.llm,
#                 system_prompt=HOTEL_AGENT_PROMPT
#             )
#             self.hotel_agent.add_tool(self.amap_tool)

#             # 创建行程规划Agent(不需要工具)
#             print("  - 创建行程规划Agent...")
#             self.planner_agent = SimpleAgent(
#                 name="行程规划专家",
#                 llm=self.llm,
#                 system_prompt=PLANNER_AGENT_PROMPT
#             )

#             print(f"✅ 多智能体系统初始化成功")
#             print(f"   景点搜索Agent: {len(self.attraction_agent.list_tools())} 个工具")
#             print(f"   天气查询Agent: {len(self.weather_agent.list_tools())} 个工具")
#             print(f"   酒店推荐Agent: {len(self.hotel_agent.list_tools())} 个工具")

#         except Exception as e:
#             print(f"❌ 多智能体系统初始化失败: {str(e)}")
#             import traceback
#             traceback.print_exc()
#             raise
    
#     def plan_trip(self, request: TripRequest) -> TripPlan:
#         """
#         使用多智能体协作生成旅行计划

#         Args:
#             request: 旅行请求

#         Returns:
#             旅行计划
#         """
#         try:
#             print(f"\n{'='*60}")
#             print(f"🚀 开始多智能体协作规划旅行...")
#             print(f"目的地: {request.city}")
#             print(f"日期: {request.start_date} 至 {request.end_date}")
#             print(f"天数: {request.travel_days}天")
#             print(f"偏好: {', '.join(request.preferences) if request.preferences else '无'}")
#             print(f"{'='*60}\n")

#             # 步骤1: 景点搜索Agent搜索景点
#             print("📍 步骤1: 搜索景点...")
#             attraction_query = self._build_attraction_query(request)
#             attraction_response = self.attraction_agent.run(attraction_query)
#             print(f"景点搜索结果: {attraction_response[:200]}...\n")

#             # 步骤2: 天气查询Agent查询天气
#             print("🌤️  步骤2: 查询天气...")
#             weather_query = f"请查询{request.city}的天气信息"
#             weather_response = self.weather_agent.run(weather_query)
#             print(f"天气查询结果: {weather_response[:200]}...\n")

#             # 步骤3: 酒店推荐Agent搜索酒店
#             print("🏨 步骤3: 搜索酒店...")
#             hotel_query = f"请搜索{request.city}的{request.accommodation}酒店"
#             hotel_response = self.hotel_agent.run(hotel_query)
#             print(f"酒店搜索结果: {hotel_response[:200]}...\n")

#             # 步骤4: 行程规划Agent整合信息生成计划
#             print("📋 步骤4: 生成行程计划...")
#             planner_query = self._build_planner_query(request, attraction_response, weather_response, hotel_response)
#             planner_response = self.planner_agent.run(planner_query)
#             print(f"行程规划结果: {planner_response[:300]}...\n")

#             # 解析最终计划
#             trip_plan = self._parse_response(planner_response, request)

#             print(f"{'='*60}")
#             print(f"✅ 旅行计划生成完成!")
#             print(f"{'='*60}\n")

#             return trip_plan

#         except Exception as e:
#             print(f"❌ 生成旅行计划失败: {str(e)}")
#             import traceback
#             traceback.print_exc()
#             return self._create_fallback_plan(request)
    
#     def _build_attraction_query(self, request: TripRequest) -> str:
#         """构建景点搜索查询 - 直接包含工具调用"""
#         keywords = []
#         if request.preferences:
#             # 只取第一个偏好作为关键词
#             keywords = request.preferences[0]
#         else:
#             keywords = "景点"

#         # 直接返回工具调用格式
#         query = f"请使用amap_maps_text_search工具搜索{request.city}的{keywords}相关景点。\n[TOOL_CALL:amap_maps_text_search:keywords={keywords},city={request.city}]"
#         return query

#     def _build_planner_query(self, request: TripRequest, attractions: str, weather: str, hotels: str = "") -> str:
#         """构建行程规划查询"""
#         query = f"""请根据以下信息生成{request.city}的{request.travel_days}天旅行计划:

# **基本信息:**
# - 城市: {request.city}
# - 日期: {request.start_date} 至 {request.end_date}
# - 天数: {request.travel_days}天
# - 交通方式: {request.transportation}
# - 住宿: {request.accommodation}
# - 偏好: {', '.join(request.preferences) if request.preferences else '无'}

# **景点信息:**
# {attractions}

# **天气信息:**
# {weather}

# **酒店信息:**
# {hotels}

# **要求:**
# 1. 每天安排2-3个景点
# 2. 每天必须包含早中晚三餐
# 3. 每天推荐一个具体的酒店(从酒店信息中选择)
# 3. 考虑景点之间的距离和交通方式
# 4. 返回完整的JSON格式数据
# 5. 景点的经纬度坐标要真实准确
# """
#         if request.free_text_input:
#             query += f"\n**额外要求:** {request.free_text_input}"

#         return query
    
#     def _parse_response(self, response: str, request: TripRequest) -> TripPlan:
#         """
#         解析Agent响应
        
#         Args:
#             response: Agent响应文本
#             request: 原始请求
            
#         Returns:
#             旅行计划
#         """
#         try:
#             # 尝试从响应中提取JSON
#             # 查找JSON代码块
#             if "```json" in response:
#                 json_start = response.find("```json") + 7
#                 json_end = response.find("```", json_start)
#                 json_str = response[json_start:json_end].strip()
#             elif "```" in response:
#                 json_start = response.find("```") + 3
#                 json_end = response.find("```", json_start)
#                 json_str = response[json_start:json_end].strip()
#             elif "{" in response and "}" in response:
#                 # 直接查找JSON对象
#                 json_start = response.find("{")
#                 json_end = response.rfind("}") + 1
#                 json_str = response[json_start:json_end]
#             else:
#                 raise ValueError("响应中未找到JSON数据")
            
#             # 解析JSON
#             data = json.loads(json_str)
            
#             # 转换为TripPlan对象
#             trip_plan = TripPlan(**data)
            
#             return trip_plan
            
#         except Exception as e:
#             print(f"⚠️  解析响应失败: {str(e)}")
#             print(f"   将使用备用方案生成计划")
#             return self._create_fallback_plan(request)
    
#     def _create_fallback_plan(self, request: TripRequest) -> TripPlan:
#         """创建备用计划(当Agent失败时)"""
#         from datetime import datetime, timedelta
        
#         # 解析日期
#         start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        
#         # 创建每日行程
#         days = []
#         for i in range(request.travel_days):
#             current_date = start_date + timedelta(days=i)
            
#             day_plan = DayPlan(
#                 date=current_date.strftime("%Y-%m-%d"),
#                 day_index=i,
#                 description=f"第{i+1}天行程",
#                 transportation=request.transportation,
#                 accommodation=request.accommodation,
#                 attractions=[
#                     Attraction(
#                         name=f"{request.city}景点{j+1}",
#                         address=f"{request.city}市",
#                         location=Location(longitude=116.4 + i*0.01 + j*0.005, latitude=39.9 + i*0.01 + j*0.005),
#                         visit_duration=120,
#                         description=f"这是{request.city}的著名景点",
#                         category="景点"
#                     )
#                     for j in range(2)
#                 ],
#                 meals=[
#                     Meal(type="breakfast", name=f"第{i+1}天早餐", description="当地特色早餐"),
#                     Meal(type="lunch", name=f"第{i+1}天午餐", description="午餐推荐"),
#                     Meal(type="dinner", name=f"第{i+1}天晚餐", description="晚餐推荐")
#                 ]
#             )
#             days.append(day_plan)
        
#         return TripPlan(
#             city=request.city,
#             start_date=request.start_date,
#             end_date=request.end_date,
#             days=days,
#             weather_info=[],
#             overall_suggestions=f"这是为您规划的{request.city}{request.travel_days}日游行程,建议提前查看各景点的开放时间。"
#         )


# # 全局多智能体系统实例
# _multi_agent_planner = None


# def get_trip_planner_agent() -> MultiAgentTripPlanner:
#     """获取多智能体旅行规划系统实例(单例模式)"""
#     global _multi_agent_planner

#     if _multi_agent_planner is None:
#         _multi_agent_planner = MultiAgentTripPlanner()

#     return _multi_agent_planner
import os
import json
import asyncio
from typing import Annotated, List, TypedDict, Dict, Any, Optional
from datetime import datetime, timedelta

# LangChain & LangGraph 核心
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser
# 1. 导入你重构后的异步服务
from ..services.llm_service import get_llm
from ..services.amap_service import get_amap_service # 导入刚才重构的
from ..models.schemas import TripRequest, TripPlan, DayPlan, Location
from ..config import get_settings

# --- 1. 定义状态 ---
class PlanState(TypedDict):
    request: TripRequest
    attractions_raw: List[Dict]  # 存储高德返回的原始景点数据
    weather_raw: Dict            # 存储原始天气数据
    hotels_raw: List[Dict]       # 存储原始酒店数据
    attractions_str: str         # 供 LLM 阅读的文案
    weather_str: str
    hotels_str: str
    final_plan_obj: Optional[TripPlan]
    error: Optional[str]

# --- 2. 节点函数 (全部改为 async) ---

async def search_attractions_node(state: PlanState):
    """真实调用高德搜索景点"""
    print("📍 节点: 调用高德 API 搜索真实景点...")
    service = await get_amap_service()
    req = state["request"]
    
    # 获取用户偏好，如果没有则搜“景点”
    pref = ",".join(req.preferences) if req.preferences else "景点"
    
    # 真实调用
    pois = await service.search_poi(keywords=pref, city=req.city)
    
    # 重点：不仅给名字，还要给坐标和 ID
    formatted_list = []
    for p in pois[:10]:
        name = p.get('name')
        addr = p.get('address')
        loc = p.get('location') # 这是 "121.4,31.2" 这种字符串
        formatted_list.append(f"- 景点名称: {name}, 地址: {addr}, 坐标: {loc}")
    return {
        "attractions_raw": pois,
         "attractions_str": "\n".join(formatted_list)
    }

async def search_weather_node(state: PlanState):
    """真实调用高德查询天气"""
    print("🌤️  节点: 调用高德 API 查询真实天气...")
    service = await get_amap_service()
    req = state["request"]
    
    weather_data = await service.get_weather(city=req.city)
    
    # 提取实时天气或预报
    # 高德返回结构通常在 lives 或 forecasts 中
    lives = weather_data.get("lives", [{}])[0]
    info = f"城市：{lives.get('city')}，天气：{lives.get('weather')}，温度：{lives.get('temperature')}度"
    
    return {
        "weather_raw": weather_data,
        "weather_str": info
    }

async def search_hotels_node(state: PlanState):
    """真实调用高德推荐酒店"""
    print("🏨 节点: 调用高德 API 搜索酒店并提取详细属性...")
    service = await get_amap_service()
    req = state["request"]
    
    kw = req.accommodation if req.accommodation else "酒店"
    pois = await service.search_poi(keywords=kw, city=req.city)
    
    formatted_list = []
    for p in pois[:5]:
        name = p.get('name', '未知酒店')
        addr = p.get('address', '未知地址')
        # 💡 核心：提取价格、评分、类型
        biz_ext = p.get('biz_ext', {})
        cost = biz_ext.get('cost') or "300-500" # 如果 API 没给，给个合理范围
        rating = p.get('rating') or "4.5"
        h_type = p.get('type', '酒店').split(';')[-1] # 取最后一级分类
        
        formatted_list.append(
            f"- 酒店名: {name}, 地址: {addr}, 价格: {cost}元, 评分: {rating}, 类型: {h_type}"
        )
    
    return {
        "hotels_raw": pois,
        "hotels_str": "\n".join(formatted_list)
    }
    
async def planner_node(state: PlanState):
    """集成真实数据生成行程单"""
    print("📋 节点: 整合真实数据生成结构化行程...")
    llm = get_llm()
    req = state["request"]
    
    # 1. 定义解析器
    parser = JsonOutputParser(pydantic_object=TripPlan)
    
    # 2. 构造极致严格的 System Prompt
    # 核心技巧：告诉模型如果不只输出 JSON，程序就会报错
    system_msg = f"""
    你是一位极致严谨的旅行规划专家。你必须将原始数据转化为标准的 JSON 格式。
    
    【输出质量硬性要求】：
    1. **完整性**：'days' 数组中的每一天，必须包含 'description'、'transportation'、'accommodation' 字段。
    2. **列表不为空**：'attractions' 列表每轮必须至少包含 2 个景点；'meals' 列表必须包含 breakfast, lunch, dinner 三项。
    3. **数据对齐**：景点和酒店的 'location' (longitude, latitude) 必须从原始数据中提取，不能为 0 或空。
    4. **预算计算**：必须根据 ticket_price 和 estimated_cost 准确计算 budget 汇总。
    【酒店填写特别要求】：
    1. **必须填充** hotel 对象下的每一个字段。
    2. 'price_range' 使用数据中的价格，例如 "450元起"。
    3. 'rating' 使用数据中的评分，例如 "4.8"。
    4. 'type' 使用数据中的类型，例如 "商务型"。
    5. 'distance' 字段：请根据酒店地址和当天的景点地址，通过你的地理常识预估一个距离（例如 "距离故宫2公里"）。
    【输出格式指南】：
    {parser.get_format_instructions()}

    【示例参考（严格按此结构输出）】：
    {{
    "city": "北京",
    "start_date": "2026-06-01",
    "end_date": "2026-06-01",
    "days": [
        {{
            "date": "2026-06-01",
            "day_index": 0,
            "description": "探索古都文化，游览皇家园林。",
            "transportation": "地铁4号线",
            "accommodation": "全季酒店北京天安门店",
            "hotel": {{
                "name": "全季酒店北京天安门店",
                "address": "东城区东华门大街",
                "location": {{ "longitude": 116.40, "latitude": 39.91 }},
                "price_range": "¥500-¥700",
                "rating": "4.7",
                "distance": "距离故宫步行约800米",
                "type": "中档舒适型",
                "estimated_cost": 600
            }},
            "attractions": [
                {{
                    "name": "故宫博物院",
                    "address": "景山前街4号",
                    "location": {{ "longitude": 116.397, "latitude": 39.917 }},
                    "visit_duration": 240,
                    "description": "明清两代皇家宫殿，世界文化遗产。",
                    "category": "历史建筑",
                    "ticket_price": 60
                }}
            ],
            "meals": [
                {{ "type": "breakfast", "name": "酒店早餐", "estimated_cost": 40 }},
                {{ "type": "lunch", "name": "老北京炸酱面", "estimated_cost": 50 }},
                {{ "type": "dinner", "name": "全聚德烤鸭", "estimated_cost": 150 }}
            ]
        }}
    ],
    "weather_info": [],
    "overall_suggestions": "夏季北京较热，建议备好防晒霜并多饮水。",
    "budget": {{
        "total_attractions": 60,
        "total_hotels": 600,
        "total_meals": 240,
        "total_transportation": 30,
        "total": 930
        }}
    }}
"""
    
    human_msg = f"""
### 📥 待处理原始数据
请将以下原始数据注入上述 JSON 结构：

1. **基本需求**：
   目的地：{req.city}，天数：{req.travel_days} 天。

2. **景点原始数据 (高德搜索结果)**：
{state['attractions_str']}

3. **天气原始数据**：
{state['weather_str']}

4. **酒店原始数据 (含价格评分)**：
{state['hotels_str']}

请立即生成完整的计划 JSON，严禁遗漏任何字段。
"""
    
    try:
        # 先拿到字典格式的结果，不要直接转 Pydantic 对象，方便我们“动手术”
        raw_plan = await (llm | parser).ainvoke([
            SystemMessage(content=system_msg),
            HumanMessage(content=human_msg)
        ])
        # --- 强制校准日期逻辑 (面试加分点：确定性治理) ---
        raw_plan["start_date"] = req.start_date
        raw_plan["end_date"] = req.end_date

        # --- 核心：后处理补全逻辑 (面试加分点) ---
        start_dt = datetime.strptime(req.start_date, "%Y-%m-%d")
        
        if "days" in raw_plan:
            for i, day in enumerate(raw_plan["days"]):
                # 如果模型没给 date，或者给错了，我们根据 start_date 和 index 强行算出来
                target_date = (start_dt + timedelta(days=i)).strftime("%Y-%m-%d")
                day["date"] = target_date 
                
                # 顺便确保 day_index 也是对的
                day["day_index"] = i
                
                # 兜底：确保 attractions 和 meals 即使为空也是列表，不是 None
                if day.get("attractions") is None: day["attractions"] = []
                if day.get("meals") is None: day["meals"] = []

        # 最后，将修正后的字典转换为 Pydantic 对象进行最终验证
        plan_obj = TripPlan(**raw_plan)
        return {"final_plan_obj": plan_obj}
        
    except Exception as e:
        print(f"❌ 补全或校验失败: {e}")
        return {"error": str(e)}

# --- 3. 构建异步图 ---

def create_trip_graph():
    workflow = StateGraph(PlanState)

    workflow.add_node("search_attractions", search_attractions_node)
    workflow.add_node("search_weather", search_weather_node)
    workflow.add_node("search_hotels", search_hotels_node)
    workflow.add_node("planner", planner_node)

    # 依然保持并行结构
    workflow.add_edge(START, "search_attractions")
    workflow.add_edge(START, "search_weather")
    workflow.add_edge(START, "search_hotels")
    
    workflow.add_edge("search_attractions", "planner")
    workflow.add_edge("search_weather", "planner")
    workflow.add_edge("search_hotels", "planner")
    
    workflow.add_edge("planner", END)

    # 编译成异步 app
    return workflow.compile()

# --- 4. 封装异步调用类 ---

class MultiAgentTripPlanner:
    def __init__(self):
        self.app = create_trip_graph()

    async def plan_trip(self, request: TripRequest) -> TripPlan:
        """运行异步 LangGraph"""
        print(f"\n🚀 开始真实 API 驱动的规划: {request.city}")
        
        initial_state = {
            "request": request,
            "attractions_raw": [],
            "weather_raw": {},
            "hotels_raw": [],
            "attractions_str": "",
            "weather_str": "",
            "hotels_str": "",
            "final_plan_obj": None,
            "error": None
        }
        
        # 使用 ainvoke 进行异步调用
        try:
            final_state = await self.app.ainvoke(
                initial_state, 
                config={"recursion_limit": 10}
            )
            
            if final_state.get("error") or not final_state.get("final_plan_obj"):
                raise ValueError(final_state.get("error") or "规划生成为空")
                
            return final_state["final_plan_obj"]
        except Exception as e:
            print(f"❌ 流程运行异常: {e}")
            # 这里可以调用之前的备用方案
            return None

# 单例
_planner = None

async def get_trip_planner_agent() -> MultiAgentTripPlanner:
    global _planner
    if _planner is None:
        _planner = MultiAgentTripPlanner()
    return _planner