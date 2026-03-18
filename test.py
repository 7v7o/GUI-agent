import json
import os

# 1. 请将大模型返回的完整 JSON 字符串粘贴在下面的三引号内
json_input = """
{
"description": "The screenshot shows the homepage of the Alipay mobile app...",
"html_code": "<!DOCTYPE html>\\n<html lang=\\"zh-CN\\">..."
}
"""

def save_output(raw_json):
    try:
        # 解析 JSON 字符串
        data = json.loads(raw_json)
        
        # 提取内容
        desc = data.get("description", "")
        html = data.get("html_code", "")
        
        # 保存 description 为 txt
        with open("page_description.txt", "w", encoding="utf-8") as f:
            f.write(desc)
        print("✅ 已保存: page_description.txt")
        
        # 保存 html_code 为 html
        with open("index.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("✅ 已保存: index.html")
        
        print(f"\\n💡 提示: 现在你可以直接右键 index.html 选择用浏览器打开查看效果了。")

    except Exception as e:
        print(f"❌ 错误: 解析失败，请确保粘贴的是完整的 JSON 格式。\\n原因: {e}")

if __name__ == "__main__":
    save_output(json_input)
