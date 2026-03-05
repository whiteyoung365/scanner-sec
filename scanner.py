import requests
import os
from concurrent.futures import ThreadPoolExecutor

# ================= 颜色定义 =================
RED = "\033[31m"
GREEN = "\033[32m"
RESET = "\033[0m"


# ================= IP地址http文本处理 =================
def http_text_processing(target_ip):
    #网页ip地址如果未加http或https则进行处理
    if not target_ip.lower().startswith(('http', 'https')):
        target_ip = 'http://' + target_ip
    if target_ip.endswith("/"):
        target_ip = target_ip[:-1]
    return target_ip

# ================= 全局变量 =================
#获取脚本当前位置
script_dir = os.path.dirname(os.path.abspath(__file__))
ip_file_path = os.path.join(script_dir,  "ip.txt")
dir_file_path = os.path.join(script_dir, "dir.txt")
print(script_dir)

# ================= requests_code请求方法 =================
def check_requests_code(base_url):
    try:
        response = requests.get(base_url, timeout=(2, 5), allow_redirects=False)
        return response
    except requests.exceptions.RequestException:
        return None

# ================= 目录扫描(get) =================
def scan_dir_get(target_ip):
    #IP地址http文本处理
    target_ip = http_text_processing(target_ip)
    keyword  = input(f"{GREEN}输入你想匹配的关键字:\n{RESET}")
    #打开网站路径txt进行请求
    try:
        with open(dir_file_path, "r", encoding="UTF-8") as f:
            for line in f:
                swagger_dir = line.strip()
                if not swagger_dir:
                    continue
                #拼接路径
                full_url = target_ip + swagger_dir

                # 发送请求，设置超时防止卡死
                response = requests.get(full_url, timeout=5)
                response_text = response.text
                # 判断状态码，只有 200-299 才视为有效访问
                if 200 <= response.status_code < 300:
                    if keyword in response_text:
                        print(f"{GREEN}检测到{full_url}中包含{keyword}信息。 {RESET}")
                    else:
                        print(f"{RED}未检测到{full_url}中包含{keyword}信息。 {RESET}")
    except FileNotFoundError:
        print(f"{RED}❌ 错误：找不到文件 {dir_file_path}{RESET}")

# ================= 目录扫描(code) =================
def scan_dir_code(set_target_ip):
    #ip地址http文本处理
    target_ip = http_text_processing(set_target_ip)
    #打开网站路径txt进行请求
    try:
        with open(dir_file_path, "r", encoding="UTF-8") as f:
            for line in f:
                swagger_dir = line.strip()
                if not swagger_dir:
                    continue
                #拼接路径
                full_url = target_ip + swagger_dir
                response = check_requests_code(full_url)
                #对返回值进行判断
                if response is not None and response.status_code == 200:
                    print(f"{GREEN}请求成功 {full_url}   {response.status_code}{RESET}")
                else:
                    print(f"{RED}{full_url}状态码为 {response} {RESET}")
                    
    except FileNotFoundError:
        print(f"{RED}❌ 错误：找不到文件 {dir_file_path}{RESET}")

# ================= IP地址使用scanner方法线程池复用 =================
def check_scanner(scanner_need):
    #线程池调用
    try:
        max_workers_str = input(f"{GREEN}请输入你的扫描线程数: \n{RESET}")
        MAX_WORKERS = int(max_workers_str)
    except ValueError:
        print(f"{RED}输入无效，默认使用 20 线程{RESET}")
        MAX_WORKERS = 20
    #获取IP地址列表
    print(f"{GREEN}开始读取IP地址列表{RESET}")
    try:
        with open(ip_file_path, "r", encoding="utf-8") as f:
            url_list = [line.strip() for line in f if line.strip()]
            
        if not url_list:
            print(f"{RED}ip.txt 为空，无法扫描{RESET}")
            return

        print(f"{GREEN}已加载 {len(url_list)} 个目标 IP{RESET}")
        print(f"{GREEN}开始扫描，线程数：{MAX_WORKERS}...{RESET}")
        print("-" * 40)

        # ip地址加入任务列表执行线程池scan_target
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            list(executor.map(scanner_need, url_list))
            
        print("-" * 40)
        print(f"{GREEN}✅ 全部扫描完成{RESET}")

    except FileNotFoundError:
        print(f"{RED}❌ 错误：找不到文件 {ip_file_path}{RESET}")

# ================= 主程序入口 =================
def main():
# ================= 开头提示 =================
    print(f"{GREEN}{'=' * 40}{RESET}")
    print(f"🚀 {GREEN}安全扫描工具{RESET}")
    print(f"{GREEN}字典文件路径：{dir_file_path}{RESET}")
    print(f"{GREEN}IP文件路径：{ip_file_path}{RESET}")
    print(f"{GREEN}{'=' * 40}{RESET}")
    
    while True:
        print(f"\n{GREEN}1. 目录扫描(200_code){RESET}")
        print(f"\n{GREEN}2. 目录扫描(关键字匹配){RESET}")
        print(f"\n{RED}0. 退出程序{RESET}")
        
        number = input(f"\n{GREEN}请输入数字选择功能: {RESET}").strip()
        
        if number == '1':
            check_scanner(scan_dir_code)
        elif number == '2':
            check_scanner(scan_dir_get)
        elif number == '0':
            print("退出程序。")
            break
        else:
            print(f"{RED}无效输入{RESET}")

if __name__ == "__main__":
    main()