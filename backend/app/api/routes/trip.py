"""旅行规划 API 路由 (LangGraph 异步版)"""

from fastapi import APIRouter, HTTPException, Depends
from ...models.schemas import (
    TripRequest,
    TripPlanResponse,
    TripPlan
)
from ...agents.trip_planner_agent import get_trip_planner_agent

router = APIRouter(prefix="/trip", tags=["旅行规划"])

@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="生成旅行计划",
    description="利用 LangGraph 多智能体协同生成旅行计划"
)
async def plan_trip(request: TripRequest):
    try:
        # 获取异步 Agent 实例
        planner = await get_trip_planner_agent()

        # 核心：调用异步规划方法
        print(f"🚀 启动 LangGraph 规划流: {request.city}")
        trip_plan = await planner.plan_trip(request)

        if not trip_plan:
            raise ValueError("智能体未能生成有效的行程计划")

        return TripPlanResponse(
            success=True,
            message="旅行计划生成成功",
            data=trip_plan
        )

    except Exception as e:
        print(f"❌ 规划失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"智能体规划失败: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """检查旅行规划服务状态"""
    try:
        # 验证服务是否能被正常初始化
        await get_trip_planner_agent()
        return {
            "status": "healthy",
            "engine": "LangGraph",
            "status_code": 200
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))