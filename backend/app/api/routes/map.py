"""地图服务 API 路由 (官方 MCP 异步版)"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from ...models.schemas import (
    POISearchResponse,
    RouteRequest,
    RouteResponse,
    WeatherResponse
)
from ...services.amap_service import get_amap_service

router = APIRouter(prefix="/map", tags=["地图服务"])

@router.get(
    "/poi",
    response_model=POISearchResponse,
    summary="搜索景点/POI"
)
async def search_poi(
    keywords: str = Query(..., description="搜索关键词", examples=["故宫"]),
    city: str = Query(..., description="城市", examples=["北京"]),
    citylimit: bool = Query(True, description="是否限制在城市范围内")
):
    try:
        service = await get_amap_service()
        # 必须 await 异步方法
        pois = await service.search_poi(keywords, city)
        
        return POISearchResponse(
            success=True,
            message="POI 搜索成功",
            data=pois
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/weather", response_model=WeatherResponse)
async def get_weather(
    city: str = Query(..., description="城市名称", examples=["上海"])
):
    try:
        service = await get_amap_service()
        # 调用异步天气查询
        weather_info = await service.get_weather(city)
        return WeatherResponse(
            success=True,
            message="天气查询成功",
            data=weather_info
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/route", response_model=RouteResponse)
async def plan_route(request: RouteRequest):
    try:
        service = await get_amap_service()
        # 调用异步路径规划
        route_info = await service.plan_route(
            origin_address=request.origin_address,
            destination_address=request.destination_address,
            route_type=request.route_type
        )
        return RouteResponse(
            success=True,
            message="路线规划成功",
            data=route_info
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    try:
        service = await get_amap_service()
        # 官方 MCP SDK 检查 session 是否活跃
        is_active = service.session is not None
        return {
            "status": "healthy" if is_active else "initializing",
            "mcp_protocol": "stdio",
            "service": "amap-mcp-server"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))