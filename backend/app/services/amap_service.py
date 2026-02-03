"""高德地图MCP服务封装"""

import os
import json
import asyncio
from contextlib import AsyncExitStack
from typing import List, Dict, Any, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo


class AmapService:
    """高德地图服务封装类"""
    
    def __init__(self):
        settings = get_settings()
        if not settings.amap_api_key:
            raise ValueError("AMAP_API_KEY 未配置")
        
        # 1. 定义如何启动 MCP 服务器 (使用 uvx 运行 amap-mcp-server)
        self.server_params = StdioServerParameters(
            command="uvx",
            args=["amap-mcp-server"],
            env={
                **os.environ, 
                "AMAP_MAPS_API_KEY": settings.amap_api_key
            }
        )
        self.session: Optional[ClientSession] = None
        self._exit_stack = None
        self._lock = asyncio.Lock() 
    
    async def _get_session(self) -> ClientSession:
        """获取或创建异步 MCP 会话 (加锁保护)"""
        # 如果 session 已经存在，直接返回，不需要进锁
        if self.session:
            return self.session

        # 进入锁，确保同一时间只有一个任务在初始化
        async with self._lock:
            # 再次检查，防止在排队期间 session 已经被别的任务初始化好了
            if self.session:
                return self.session
            
            print("🚀 正在初始化唯一的 Amap MCP 会话...")
            self._exit_stack = AsyncExitStack()
            
            try:
                read_stream, write_stream = await self._exit_stack.enter_async_context(
                    stdio_client(self.server_params)
                )
                self.session = await self._exit_stack.enter_async_context(
                    ClientSession(read_stream, write_stream)
                )
                await self.session.initialize()
                print("✅ 成功建立官方 MCP 会话 (独占锁保护)")
                return self.session
            except Exception as e:
                print(f"❌ MCP 初始化失败: {e}")
                # 出错时清理现场
                await self._exit_stack.aclose()
                self.session = None
                raise e
    
    async def search_poi(self, keywords: str, city: str) -> List[Dict[str, Any]]:
        """搜索 POI (景点、酒店等)"""
        try:
            session = await self._get_session()
            
            # 官方调用方式：call_tool(name, arguments)
            result = await session.call_tool(
                "maps_text_search", 
                arguments={
                    "keywords": keywords,
                    "city": city,
                    "citylimit": "true"
                }
            )
            
            # result.content 是一个列表，通常第一个元素包含 JSON 字符串
            raw_content = result.content[0].text if result.content else "{}"
            data = json.loads(raw_content)
            
            # 提取高德返回的 pois 列表
            return data.get("pois", [])
            
        except Exception as e:
            print(f"❌ POI搜索失败: {e}")
            return []
    
    async def get_weather(self, city: str) -> Dict[str, Any]:
        """查询天气"""
        try:
            session = await self._get_session()
            result = await session.call_tool(
                "maps_weather",
                arguments={"city": city}
            )
            raw_content = result.content[0].text if result.content else "{}"
            return json.loads(raw_content)
        except Exception as e:
            print(f"❌ 天气查询失败: {e}")
            return {}
    
    async def plan_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking"
    ) -> Dict[str, Any]:
        """
        规划路线 (异步官方 MCP 版)
        支持: walking, driving, transit
        """
        try:
            session = await self._get_session()
            
            # 1. 映射官方 MCP 工具名
            tool_map = {
                "walking": "maps_direction_walking_by_address",
                "driving": "maps_direction_driving_by_address",
                "transit": "maps_direction_transit_integrated_by_address"
            }
            tool_name = tool_map.get(route_type, "maps_direction_walking_by_address")
            
            # 2. 准备参数
            arguments = {
                "origin_address": origin_address,
                "destination_address": destination_address
            }
            if origin_city: arguments["origin_city"] = origin_city
            if destination_city: arguments["destination_city"] = destination_city
            
            # 3. 调用工具
            print(f"🛣️  正在规划路线: {origin_address} -> {destination_address} ({route_type})")
            result = await session.call_tool(tool_name, arguments=arguments)
            
            # 4. 解析 JSON 内容
            raw_text = result.content[0].text if result.content else "{}"
            return json.loads(raw_text)
            
        except Exception as e:
            print(f"❌ 路线规划失败: {e}")
            return {}

    async def geocode(self, address: str, city: Optional[str] = None) -> Optional[Location]:
        """
        地理编码: 地址转经纬度
        """
        try:
            session = await self._get_session()
            arguments = {"address": address}
            if city: arguments["city"] = city

            result = await session.call_tool("maps_geo", arguments=arguments)
            raw_text = result.content[0].text if result.content else "{}"
            data = json.loads(raw_text)
            
            # 解析高德返回的数据格式 (通常在 geocodes 列表中)
            geocodes = data.get("geocodes", [])
            if geocodes:
                # 高德返回的 location 是 "lng,lat" 字符串
                lng_lat = geocodes[0].get("location", "").split(",")
                if len(lng_lat) == 2:
                    return Location(
                        longitude=float(lng_lat[0]), 
                        latitude=float(lng_lat[1])
                    )
            return None
        except Exception as e:
            print(f"❌ 地理编码失败: {e}")
            return None

    async def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """
        获取 POI 详情 (包含图片、评分、评论等)
        """
        try:
            session = await self._get_session()
            # 对应官方 amap-mcp-server 的工具名
            result = await session.call_tool(
                "maps_search_detail", 
                arguments={"id": poi_id}
            )
            
            raw_text = result.content[0].text if result.content else "{}"
            data = json.loads(raw_text)
            
            # 提取详情数据 (高德通常放在 pois 数组中)
            pois = data.get("pois", [])
            return pois[0] if pois else {}
            
        except Exception as e:
            print(f"❌ 获取 POI 详情失败: {e}")
            return {}
    
    async def close(self):
        """关闭服务，释放子进程资源"""
        if self._exit_stack:
            await self._exit_stack.aclose()
            self.session = None
            print("🔄 已关闭 MCP 会话并回收子进程")

# 创建全局服务实例
_amap_service = None


async def get_amap_service() -> AmapService:
    global _amap_service
    if _amap_service is None:
        _amap_service = AmapService()
    return _amap_service

