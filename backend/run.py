
"""启动脚本 (run.py)"""

import uvicorn
import sys
from app.config import get_settings, validate_config

def main():
    # 1. 在启动服务器前，先验证 API Key 是否都填了
    try:
        validate_config()
    except ValueError as e:
        # 如果配置校验失败，打印错误并退出，不启动服务器
        print(f"\n❌ 服务启动失败: {e}")
        sys.exit(1)

    # 2. 获取配置
    settings = get_settings()
    
    print(f"🚀 {settings.app_name} 正在启动...")
    print(f"📍 地址: http://{settings.host}:{settings.port}")
    print(f"🛠️  Debug 模式: {settings.debug}")

    # 3. 运行 uvicorn
    # 注意：reload=settings.debug 意味着只有在 .env 里 DEBUG=True 时才会热重载
    uvicorn.run(
        "app.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )

if __name__ == "__main__":
    main()
    
# import uvicorn
# from app.config import get_settings

# if __name__ == "__main__":
#     settings = get_settings()
    
#     uvicorn.run(
#         "app.api.main:app",
#         host=settings.host,
#         port=settings.port,
#         reload=True,
#         log_level=settings.log_level.lower()
#     )

