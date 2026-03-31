import os
import re

def fix_html_print_issue(html_path, output_html_path=None):
    # 获取当前工作目录
    working_dir = os.getcwd()
    # 获取当前脚本的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 确保html_path是绝对路径
    if not os.path.isabs(html_path):
        # 先检查当前工作目录
        working_path = os.path.join(working_dir, html_path)
        if os.path.exists(working_path):
            html_path = working_path
        else:
            # 如果工作目录不存在，再检查脚本所在目录
            html_path = os.path.join(script_dir, html_path)
    
    # 如果没有指定输出路径，默认在原文件名后添加_fixed
    if output_html_path is None:
        base, ext = os.path.splitext(html_path)
        output_html_path = f"{base}_fixed{ext}"
    else:
        # 确保输出路径是绝对路径
        if not os.path.isabs(output_html_path):
            output_html_path = os.path.join(working_dir, output_html_path)
    
    # 读取原始HTML文件
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # 1. 修改CSS，移除高度限制
    # 移除.page类的height: 100vh
    html_content = re.sub(r'\.page\s*\{[^}]*height:\s*100vh;[^}]*\}', 
                         lambda m: m.group(0).replace('height: 100vh;', ''), 
                         html_content)
    
    # 2. 修改.scroll-container，让它能够自然扩展
    html_content = re.sub(r'\.scroll-container\s*\{[^}]*flex:\s*1;[^}]*\}', 
                         lambda m: m.group(0).replace('flex: 1;', ''), 
                         html_content)
    
    html_content = re.sub(r'\.scroll-container\s*\{[^}]*min-height:\s*0;[^}]*\}', 
                         lambda m: m.group(0).replace('min-height: 0;', ''), 
                         html_content)
    
    # 3. 修改渲染逻辑，确保所有消息都被渲染
    # 将ChunkedRenderer的batchSize设置为一个很大的数，确保一次性渲染所有消息
    html_content = re.sub(r'this\.batchSize\s*=\s*\d+;', 
                         'this.batchSize = 10000;', 
                         html_content)
    
    # 4. 禁用滚动容器的overflow-y
    html_content = re.sub(r'\.scroll-container\s*\{[^}]*overflow-y:\s*auto;[^}]*\}', 
                         lambda m: m.group(0).replace('overflow-y: auto;', 'overflow-y: visible;'), 
                         html_content)
    
    # 5. 添加打印样式
    print_css = '''
    <style>
    @media print {
        body { overflow: visible !important; }
        .page { height: auto !important; }
        .scroll-container { overflow: visible !important; height: auto !important; }
        .message-list { height: auto !important; }
        /* 确保打印时所有元素都可见 */
        * { overflow: visible !important; height: auto !important; }
    }
    </style>
    '''
    
    # 将打印样式添加到head标签内
    html_content = re.sub(r'(</head>)', print_css + r'\1', html_content)
    
    # 保存修改后的HTML文件
    with open(output_html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"已生成修复后的HTML文件：{output_html_path}")
    print("现在您可以在浏览器中打开此文件，然后使用Ctrl+P打印为PDF，所有内容都将被包含在内！")

if __name__ == "__main__":
    # 获取当前工作目录
    working_dir = os.getcwd()
    # 获取当前脚本的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 收集所有HTML文件
    html_files = []
    # 检查当前工作目录
    for file in os.listdir(working_dir):
        if file.endswith('.html'):
            html_files.append(os.path.join(working_dir, file))
    # 检查脚本所在目录
    for file in os.listdir(script_dir):
        if file.endswith('.html'):
            file_path = os.path.join(script_dir, file)
            if file_path not in html_files:
                html_files.append(file_path)
    
    # 检查是否找到HTML文件
    if not html_files:
        print("未找到任何HTML文件")
        print(f"当前工作目录：{working_dir}")
        print(f"脚本所在目录：{script_dir}")
        print("请确保HTML文件与脚本在同一目录下，或者在当前工作目录中")
    else:
        print("找到以下HTML文件并开始处理：")
        for file_path in html_files:
            print(f"处理文件：{os.path.basename(file_path)}")
            fix_html_print_issue(file_path)
    input("按任意键退出...")