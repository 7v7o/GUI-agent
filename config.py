import os
from pathlib import Path
from dotenv import load_dotenv

# 1. 加载 .env 文件 
load_dotenv(override=True,verbose=True)

# ==========================================
# 🤖 LLM 模型配置 (Gemini)
# ==========================================
# 读取环境变量中的 Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL")

# 指定 Gemini 模型名称
MODEL_NAME = "gemini-3-pro-preview"
TEMPERATURE = 1.0


PROJECT_ROOT = Path(__file__).parent.parent.resolve()


DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
SRC_DIR = PROJECT_ROOT / "src"

# # 初始化时打印一下路径，确保加载正确 (正式运行时可以注释掉)
# print(f"🚀 Agent 项目根目录已加载: {PROJECT_ROOT}")