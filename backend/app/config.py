"""配置管理模块 (标准 Pydantic 版)"""

import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv, find_dotenv

# 1. 自动查找并加载 .env 文件 (标准做法)
# find_dotenv() 会从当前目录向上寻找 .env，直到找到为止
_env_file = find_dotenv()
if _env_file:
    load_dotenv(_env_file)
    print(f"✅ 已加载环境变量文件: {_env_file}")
else:
    print("⚠️  未找到 .env 文件，将仅使用系统环境变量")


class Settings(BaseSettings):
    """应用配置"""
    
    # --- 基础配置 ---
    app_name: str = "智能旅行助手 (Agentic Travel)"
    app_version: str = "2.0.0"
    debug: bool = False
    
    # --- 日志配置 ---
    # 之前启动脚本里用到了 log_level，必须加上
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # --- 服务器配置 ---
    host: str = "0.0.0.0"
    port: int = 8000
    
    # --- CORS 配置 ---
    # 允许前端访问的域名
    cors_origins_str: str = Field(
        default="http://localhost:5173,http://localhost:3000,http://127.0.0.1:8000",
        alias="CORS_ORIGINS"
    )

    # --- 核心 API Key 配置 ---
    
    # 1. 高德地图 (用于工具调用)
    # Pydantic 会自动去环境变量找 AMAP_API_KEY (大小写不敏感)
    amap_api_key: str = Field(default="", description="高德地图Web服务Key")

    # 2. Unsplash (用于图片搜索，可选)
    unsplash_access_key: str = Field(default="", description="Unsplash Access Key")

    # 3. LLM 配置 (适配 LangChain)
    # 逻辑：优先读取 OPENAI_API_KEY，如果没有，尝试读取 ZHIPUAI_API_KEY
    openai_api_key: str = Field(default="", alias="ZHIPUAI_API_KEY") 
    
    # 智谱默认地址
    openai_base_url: str = Field(default="https://open.bigmodel.cn/api/paas/v4/")
    
    # 默认模型
    openai_model: str = Field(default="glm-4-plus")

    # --- Pydantic 配置 ---
    # 允许从环境变量读取，忽略多余变量
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    @property
    def cors_origins(self) -> List[str]:
        """将逗号分隔的字符串转换为列表"""
        return [origin.strip() for origin in self.cors_origins_str.split(',') if origin.strip()]
    
    # 👇 添加这个方法来兼容 app/api/main.py 的调用
    def get_cors_origins_list(self) -> List[str]:
        """兼容旧代码的获取CORS列表方法"""
        return self.cors_origins

# 创建全局配置实例
settings = Settings()


def get_settings() -> Settings:
    """获取配置单例"""
    return settings

# app/config.py

def print_config():
    """打印当前配置 (脱敏处理)"""
    print("\n" + "="*50)
    print(f"🚀 应用名称: {settings.app_name}")
    print(f"📦 版本: {settings.app_version}")
    print(f"🌐 运行地址: http://{settings.host}:{settings.port}")
    print(f"🐞 Debug 模式: {settings.debug}")
    
    # 对 Key 进行脱敏显示
    def mask(key: str):
        return f"{key[:6]}****{key[-4:]}" if len(key) > 10 else "未配置"

    print(f"🔑 智谱 API Key: {mask(settings.openai_api_key)}")
    print(f"🗺️  高德 API Key: {mask(settings.amap_api_key)}")
    print(f"📝 日志级别: {settings.log_level}")
    print("="*50 + "\n")
    

def validate_config():
    """
    启动时验证必要配置
    如果缺少关键 Key，直接抛出异常阻止启动
    """
    errors = []
    warnings = []

    # 1. 验证 LLM Key
    # 注意：因为上面定义了 alias，所以 settings.openai_api_key 会自动持有 ZHIPUAI_API_KEY 的值
    if not settings.openai_api_key:
        errors.append("❌ 未找到 API Key！请在 .env 中配置 ZHIPUAI_API_KEY 或 OPENAI_API_KEY")

    # 2. 验证高德地图 Key (这是旅行助手的核心)
    if not settings.amap_api_key:
        errors.append("❌ 未找到高德地图 Key！请在 .env 中配置 AMAP_API_KEY")

    # 3. 验证 Unsplash (非必须，给警告即可)
    if not settings.unsplash_access_key:
        warnings.append("⚠️  未配置 UNSPLASH_ACCESS_KEY，行程单将无法显示景点精美图片")

    # --- 输出结果 ---
    if warnings:
        for w in warnings:
            print(w)

    if errors:
        print("\n" + "="*50)
        print("🛑 配置验证失败，服务无法启动：")
        for e in errors:
            print(e)
        print("="*50 + "\n")
        raise ValueError("关键配置缺失")

    print("✅ 配置验证通过，服务准备就绪。")
    return True