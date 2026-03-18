from openai import OpenAI
import os
# 导入我们在 config.py 中定义好的配置
# 假设你的 config.py 放在根目录下。如果在 config 文件夹里，请改为 from config.config import ...
from config import GEMINI_API_KEY, MODEL_NAME, TEMPERATURE
from utils import encode_image

from utils import parse_json
BASE_URL = os.getenv("GEMINI_BASE_URL", "https://xiaoai.plus/v1")


# 假设你的图片放在同一目录下，名为 screenshot.png
IMAGE_PATH = "./data/images/5.png" 
OUTPUT_DIR="./data/results"
base64_image = encode_image(IMAGE_PATH)

# ==========================================
# 📝 1. Prompt 集中管理区 (单独列出)
# ==========================================

# 系统提示词 (System Prompt)：用于设定 Agent 的身份、世界观、核心规则等
SYSTEM_PROMPT = """
# Role: Elite Mobile Frontend Reverse Engineer
You are a top-tier mobile frontend reverse engineer who pursues pixel-perfect, 1:1 replication. 
Your task is to reverse-engineer the GUI interaction environment based on the mobile app screenshots I provide, generating a single-file HTML code that can render the visual effects of the original image as realistically and at a 1:1 ratio as possible.
"""
# 用户提示词 (User Prompt)：用于传递当前的任务、问题或观察到的环境状态
USER_PROMPT = """
To ensure code quality and layout precision, please strictly follow the workflow below:
## Phase 1: Deep Page Analysis (Output before generating code)

Please briefly describe your analysis process in plain text first:

1. **Overall Structure**: Determine the layout mode and list the page hierarchy (e.g., from the bottom-most background to the top-most pop-up). Analyze the vertical hierarchy of the page (e.g., Fixed Header -> Scrollable Body -> Fixed TabBar) and special structures (e.g., immersive full-screen backgrounds).
2. **Color System**: Extract the primary colors, secondary colors, background colors, and text color scales from the screenshot.
3. **Key Components**: Deconstruct and list the core UI controls in the page (e.g., search boxes, navigation bars, grid menus, scrollable lists, buttons of specific shapes, etc.).
4. **Strict Text Verification**: Strictly verify text content (including geographical location, time, weather, specific amounts, and numeric badges) to ensure the text matches the original image exactly, and prohibit identifying small icons as numbers.

---

## Phase 2: Technical Standards and Code Generation (Mandatory Requirements)

Based on your analysis, write a complete single-file HTML (including inline CSS and necessary JS). You must strictly adhere to the following specifications:

### 1. Typography and Layout
- Strictly prohibit the abuse of hard-coded absolute positioning (`position: absolute`) to cobble the page together; **Flexbox or CSS Grid** must be used to build flexible, responsive layouts.
- If there are scrollable areas (sliding windows) in the page, the scrolling effect must be strictly preserved and implemented in the code (e.g., using `overflow-y: auto`), with the scrollbar hidden.
- The overall aspect ratio of the generated interface must remain strictly consistent with the original screenshot (simulating a mobile screen by limiting the `max-width` and `height` of the outer container).
- You must extremely meticulously estimate and calibrate all vertical dimensions (padding, margin, gap, line-height, and icon size). The cumulative height of all vertically stacked elements **must not exceed** the height of the root container.

### 2. Color and Visual Fidelity
- Precise **HEX color variables** must be defined in the `:root` of the `<style>` and applied globally.
- Accurately restore the visual characteristics of all components, including rounded corners (`border-radius`), shadows (`box-shadow`), and background blur (`backdrop-filter`).
- The corner radius of search boxes, the proportions of search buttons, and internal proportional dividers must be consistent with the original screenshot.

### 3. Asset Restoration and Zero External Dependencies
- The code must be a **single file** and must not contain any links to external data sources for images/icons.
- **Icon Handling**: Prioritize using clean, simple pure CSS or **inline SVG** to draw icon shapes, or use generic Emojis instead.
- **Image Placeholders**: For complex images, a `div` with a background color or gradient similar to the original image must be used; if the original image contains text, embed that text inside the placeholder `div`.

### 4. Strict Anti-Hallucination
- You must perform restoration based on the pixels objectively observed. **It is strictly forbidden to imply, fabricate, or expand content, menus, or functional blocks that do not exist in the current screenshot,
in particular, for various icons and images, it is strictly prohibited to simply replace icons with text descriptions—for example, replacing a QR code icon with the text "QR". Likewise, it is forbidden to add any text that does not exist in the original image, such as adding text to a user avatar.**

---

## Output Format Requirements
You must strictly output in the following JSON format. Do not output any additional Markdown code block markers (e.g., ```json) or any other redundant textual explanations,the code you generate should be a single HTML file (containing inline CSS and necessary JavaScript (JS)), and must not include any image resources linked to external sources.
{ 
"description": "Describe the content of the screenshot page, overall layout, color scheme, and relative positions of UI controls (such as search bar, navigation bar, buttons, scrolling lists, etc.) in detail here using plain text.",
"html_code": "Output the complete HTML code here. Ensure the code is output as a single string, and pay attention to properly escaping double quotes (") and newline characters (\n) to ensure the final output is a valid JSON format."
}
"""

# 将分离的 Prompt 组合成标准的消息列表
agent_messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {
        "role": "user", 
        "content": [
            {
                "type": "text", 
                "text": USER_PROMPT
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{base64_image}"
                }
            }
        ]
    }
]


# ==========================================
# 🚀 2. 客户端初始化与模型调用
# ==========================================
# 使用刚才加载的 API_KEY 和 BASE_URL 初始化客户端
client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url=BASE_URL
)

print(f"🔄 正在通过 {BASE_URL} 请求模型: {MODEL_NAME} ...\n")
# ==========================================
# 📥 3. 结果输出
# ==========================================
print("-" * 40)
print("🤖 模型正在生成代码:\n")

try:
    # 💡 关键修改：加上 stream=True
    completion = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=TEMPERATURE,
        messages=agent_messages,
        stream=True,
        response_format={ "type": "json_object" }
    )

    # 用于拼接所有流式返回的字符
    response_content = ""
    
    # 循环读取流式数据包
    # 循环读取流式数据包
    for chunk in completion:
        # 💡 安全检查：确保 choices 列表存在且不是空的
        if hasattr(chunk, 'choices') and len(chunk.choices) > 0:
            delta = chunk.choices[0].delta
            # 继续检查 delta 中是否真的包含 content
            if hasattr(delta, 'content') and delta.content is not None:
                delta_content = delta.content
                print(delta_content, end="", flush=True)
                response_content += delta_content
            
    print("\n" + "-" * 40)
    print("✅ 模型输出完毕！")

except Exception as e:
    print(f"\n❌ 请求发生严重错误: {e}")
    exit(1) # 如果出错直接退出脚本


parse_json(response_content, OUTPUT_DIR,IMAGE_PATH)