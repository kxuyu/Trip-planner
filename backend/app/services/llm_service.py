"""LLM服务模块 (基于 LangChain 标准架构)"""

import os
# 使用官方标准的 OpenAI 适配器 (兼容智谱、DeepSeek 等)
from langchain_openai import ChatOpenAI
from ..config import get_settings

# 全局LLM实例
_llm_instance = None

def get_llm() -> ChatOpenAI:
    """
    获取配置好的 ChatOpenAI 实例 (单例模式)
    
    Returns:
        ChatOpenAI: 可以直接用于 LangGraph 和 Chain 的标准 LLM 对象
    """
    global _llm_instance
    
    if _llm_instance is None:
        settings = get_settings()
        
        # 1. 获取配置 (假设你的 settings 里面有这些字段)
        # 如果你的 settings 字段名不同，请在这里修改
        api_key = settings.openai_api_key 
        base_url = settings.openai_base_url
        model_name = settings.openai_model
        
        # 2. 实例化 ChatOpenAI
        # 这里的关键是使用 openai_api_base 来适配智谱/DeepSeek
        _llm_instance = ChatOpenAI(
            model=model_name,
            openai_api_key=api_key,
            openai_api_base=base_url,
            temperature=0.1,      # Agent 规划任务建议低温度，更严谨
            streaming=True,       # 开启流式输出，对前端体验很重要
            max_retries=3         # 网络波动重试
        )
        
        print(f"✅ LLM服务初始化成功 (LangChain)")
        print(f"   API Base: {base_url}")
        print(f"   模型: {model_name}")
    
    return _llm_instance

def reset_llm():
    """重置LLM实例"""
    global _llm_instance
    _llm_instance = None