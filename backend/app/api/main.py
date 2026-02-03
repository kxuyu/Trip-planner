"""FastAPI 主应用入口"""

import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 1. 导入配置
from ..config import get_settings, validate_config, print_config
# 2. 导入路由
from .routes import trip, poi, map as map_routes
# 3. 导入需要管理生命周期的服务
from ..services.amap_service import get_amap_service

# --- 生命周期管理 (Lifespan) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    管理应用的生命周期：
    1. 启动时：验证配置、打印信息
    2. 运行中：yield
    3. 关闭时：关闭 MCP 会话，释放子进程
    """
    # --- Startup 逻辑 ---
    settings = get_settings()
    print("\n" + "="*60)
    print(f"🚀 {settings.app_name} v{settings.app_version} 正在启动...")
    
    # 验证配置
    try:
        validate_config()
        print("✅ 配置验证通过")
    except ValueError as e:
        print(f"❌ 配置验证失败: {e}")
        # 在生产环境下，配置失败应阻止启动
        raise SystemExit(1)
        
    print_config()
     # --- [Startup] 2. 预热 MCP 服务 (核心修复) ---
    print("🔄 正在预热高德 MCP 会话 (建立子进程连接)...")
    try:
        # 获取服务单例
        amap_service = await get_amap_service()
        # 手动调用内部的 _get_session。
        # 此时只有一个任务在运行，且我们在 map_service.py 里加了 Lock，
        # 这能确保后续请求进来时，session 已经处于 Ready 状态。
        await amap_service._get_session()
        print("✅ 高德 MCP 会话预热成功，子进程已就绪")
    except Exception as e:
        print(f"⚠️ MCP 服务预热失败 (可能影响 Agent 运行): {e}")

    print("📚 API文档: http://localhost:8000/docs")
    print("="*60 + "\n")

    yield  # --- [Running] 这里是应用对外提供服务的阶段 ---

    # --- Shutdown 逻辑 ---
    print("\n" + "="*60)
    print("👋 正在执行 Shutdown 流程...")
    
    # 【核心修改】释放 MCP 占用的子进程资源
    try:
        # 获取单例
        amap_service = await get_amap_service()
        # 调用我们之前重构的 close 方法
        await amap_service.close()
        print("✅ 已成功关闭高德 MCP 会话")
    except Exception as e:
        print(f"⚠️ 关闭 MCP 服务时出错: {e}")
        
    print("✅ 应用已安全关闭")
    print("="*60 + "\n")


# --- 创建 FastAPI 应用 ---
settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="智能旅行规划助手 API (LangGraph & MCP 版)",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan  # 注入生命周期管理器
)

# --- 配置 CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 注册路由 ---
# 确保各个路由模块内部使用了 async def
app.include_router(trip.router, prefix="/api")
app.include_router(poi.router, prefix="/api")
app.include_router(map_routes.router, prefix="/api")

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": settings.app_name,
        "status": "online",
        "engine": "LangGraph + ZhipuAI",
        "mcp_protocol": "v1.0"
    }

@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    # 建议通过 run.py 启动，但保留此入口方便调试
    uvicorn.run(
        "app.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )