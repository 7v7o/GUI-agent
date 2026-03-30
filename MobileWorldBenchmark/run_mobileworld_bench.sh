#!/bin/bash

# ==========================================
# MobileWorldBench 一键评测脚本 (API 调用版)
# ==========================================

# 1. 核心参数配置（使用前请修改这里）
API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"  # 替换为你的真实 API Key (必须有额度)
BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1" # 阿里云百炼为例
MODEL_NAME="qwen-vl-max"

# 数据集图片所在目录（根据你实际下载的路径修改）
QA_IMAGE_ROOT="/diskpool/fengyr/MobileWorldBenchData/qa_images"
GEN_IMAGE_ROOT="/diskpool/fengyr/MobileWorldBenchData/gen_images"

CONFIG_FILE="config/auto_api_config.yaml"

echo "🚀 开始准备 MobileWorldBench 评测环境..."

# 2. 避坑指南一：修复 Numpy 2.0 与 Pandas 的底层 C 接口冲突
echo "📦 正在检查并修复 pandas/numpy 依赖..."
pip install "numpy<2.0.0" pandas -q

# 3. 自动生成配置文件
echo "📝 正在生成模型配置文件: $CONFIG_FILE"
mkdir -p config
cat <<EOF > $CONFIG_FILE
model: "$MODEL_NAME"
out_name: "auto_api_test"
base_url: "$BASE_URL"
api_key: "$API_KEY"
EOF

# 4. 避坑指南二：创建输出文件夹，防止脚本最后保存 csv 时报错崩溃
echo "📁 检查并创建 outputs 目录..."
mkdir -p outputs

# 5. 运行 QA 任务评测
echo "🧠 [1/2] 正在启动 QA (问答) 任务评测..."
# 调用官方提供的 QA 评测脚本
python scripts/eval_qa.py $CONFIG_FILE --image_root $QA_IMAGE_ROOT

# 6. 运行 Generation 任务评测
echo "✍️ [2/2] 正在启动 Generation (生成) 任务评测..."
# 调用官方提供的生成评测脚本
python scripts/eval_gen.py $CONFIG_FILE --image_root $GEN_IMAGE_ROOT

echo "🎉 全部评测运行完毕！"
echo "📂 结果已安全保存在 outputs/ 目录下，请查看带有 'auto_api_test' 后缀的 CSV 文件。"