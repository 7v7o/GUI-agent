import os
import base64

import json
from pathlib import Path
def encode_image(image_path):
    """读取本地图片并进行 Base64 编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')
    


# def parse_json(raw_json, target_dir):
#     """
#     解析 JSON 并保存到指定路径
#     """
#     try:
#         # 解析 JSON 字符串
#         data = json.loads(raw_json)
        
#         # 提取内容
#         desc = data.get("description", "")
#         html = data.get("html_code", "")
        
#         # 2. 检查并创建目标文件夹
#         if not os.path.exists(target_dir):
#             os.makedirs(target_dir)
#             print(f"📁 已创建文件夹: {target_dir}")

#         # 3. 构建完整的文件路径
#         desc_path = os.path.join(target_dir, "page_description.txt")
#         html_path = os.path.join(target_dir, "index.html")
        
#         # 保存描述文件
#         with open(desc_path, "w", encoding="utf-8") as f:
#             f.write(desc)
#         print(f"✅ 已保存描述: {desc_path}")
        
#         # 保存 HTML 文件
#         with open(html_path, "w", encoding="utf-8") as f:
#             f.write(html)
#         print(f"✅ 已保存网页: {html_path}")
        
#         print(f"\n🚀 处理完成！文件存放在: {os.path.abspath(target_dir)}")

#     except json.JSONDecodeError:
#         print("❌ 错误: 字符串不是有效的 JSON 格式，请检查粘贴的内容是否完整（包括首尾的大括号）。")
#     except Exception as e:
#         print(f"❌ 发生未知错误: {e}")



def parse_json(raw_json, target_dir, image_filename):
    """
    解析 JSON 并保存到指定路径，输出文件名与原图片名保持一致 (增加 LLM 容错性)
    
    参数:
    - raw_json: LLM 返回的原始字符串
    - target_dir: 保存文件的目标目录
    - image_filename: 原始图片的文件名或路径 (例如: "953254cdd4e241cf049ac24a341803ec.png")
    """
    try:
        # --- 新增逻辑：提取图片的基础文件名 ---
        # 比如传入 "/path/to/953254c.png"，base_name 会变成 "953254c"
        base_name = os.path.splitext(os.path.basename(image_filename))[0]

        # 1. 剥离 Markdown 外壳
        start_idx = raw_json.find('{')
        end_idx = raw_json.rfind('}')
        
        if start_idx == -1 or end_idx == -1:
            raise ValueError("未找到有效的 JSON 对象结构 (缺少大括号 {})")
            
        json_str = raw_json[start_idx:end_idx+1]
        
        # 2. 解析 JSON
        data = json.loads(json_str, strict=False)
        
        # 3. 提取内容
        desc = data.get("description", "")
        html = data.get("html_code", "")
        
        # 4. 后置清洗：处理过度转义的问题
        html = html.replace('\\n', '\n').replace('\\"', '"').replace('\\/', '/')
        desc = desc.replace('\\n', '\n')
        
        # 5. 检查并创建目标文件夹
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            print(f"📁 已创建文件夹: {target_dir}")

        # 6. 构建完整的文件路径 (使用动态生成的 base_name)
        desc_path = os.path.join(target_dir, f"{base_name}.txt")
        html_path = os.path.join(target_dir, f"{base_name}.html")
        
        # 保存描述文件
        with open(desc_path, "w", encoding="utf-8") as f:
            f.write(desc)
        print(f"✅ 已保存描述: {desc_path}")
        
        # 保存 HTML 文件
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"✅ 已保存网页: {html_path}")
        
        print(f"\n🚀 处理完成！文件存放在: {os.path.abspath(target_dir)}")

    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析错误: {e}")
        # 确保 json_str 存在才打印片段
        if 'json_str' in locals():
            print("💡 发生断裂的文本片段示例:\n", json_str[max(0, e.pos-50):e.pos+50])
    except Exception as e:
        print(f"❌ 发生未知错误: {e}")