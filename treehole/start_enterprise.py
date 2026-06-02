"""
心语树洞企业版 - 启动脚本
"""
import uvicorn
from app.config import settings
import sys
import os

def check_requirements():
    """检查前置条件"""
    print("\n" + "="*60)
    print("  🌳 心语树洞企业版 v2.0 - 启动检查")
    print("="*60 + "\n")
    
    # 检查.env文件
    if not os.path.exists('.env'):
        print("⚠️  警告: 未找到.env文件")
        print("   请复制 .env.example 为 .env 并配置数据库信息\n")
    
    # 检查上传目录
    if not os.path.exists('static/uploads'):
        os.makedirs('static/uploads')
        print("✅ 创建上传目录: static/uploads\n")
    
    print(f"📊 数据库: {settings.DATABASE_NAME}@{settings.DATABASE_HOST}:{settings.DATABASE_PORT}")
    print(f"🤖 Ollama: {settings.OLLAMA_URL}")
    print(f"🌐 访问地址: http://localhost:8000")
    print(f"📖 API文档: http://localhost:8000/docs")
    print("="*60 + "\n")

if __name__ == "__main__":
    check_requirements()
    
    try:
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=settings.DEBUG
        )
    except Exception as e:
        print(f"\n❌ 启动失败: {str(e)}")
        print("\n请检查:")
        print("1. MySQL是否已启动")
        print("2. .env配置是否正确")
        print("3. 数据库是否已初始化")
        sys.exit(1)
