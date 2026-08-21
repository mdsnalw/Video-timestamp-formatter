#!/usr/bin/env python3
"""
Auto-detect Obsidian active file and populate Markdown path field.
"""
import re
import sys
import os
import subprocess
import tkinter as tk


def get_active_window_title():
    """获取当前活动窗口的标题"""
    try:
        # 使用 PowerShell 获取活动窗口
        result = subprocess.run(
            ['powershell', '-Command',
             '(Get-Process -Id (Get-WindowInfo -ErrorAction SilentlyContinue).ProcessId)[0].MainWindowTitle'],
            capture_output=True, text=True, timeout=5, encoding='utf-8', errors='replace'
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except:
        pass

    # 备用方案：使用 win32gui（如果可用）
    try:
        import win32gui
        hwnd = win32gui.GetForegroundWindow()
        if hwnd:
            return win32gui.GetWindowText(hwnd)
    except:
        pass

    return ""


def is_obsidian_window(title):
    """检查是否为 Obsidian 窗口"""
    return 'Obsidian' in title or 'obsidian' in title.lower()


def extract_filename_from_title(title):
    """从窗口标题中提取文件名"""
    # Obsidian 标题格式: "文件名 - Obsidian"
    if ' - Obsidian' in title:
        filename = title.replace(' - Obsidian', '').strip()
    elif ' - Obsidian.md' in title:
        filename = title.replace(' - Obsidian.md', '').strip() + '.md'
    else:
        # 尝试其他格式
        match = re.search(r'([^/\\:]+\.md)\s*[-–—]\s*Obsidian', title)
        if match:
            filename = match.group(1)
        else:
            return None
    return filename


def find_file_in_vault(filename, vault_paths=None):
    """在 Obsidian vault 中查找文件"""
    if vault_paths is None:
        vault_paths = get_default_vault_paths()
    
    # 只匹配文件名（不含路径）
    base_name = os.path.basename(filename)
    
    for vault_path in vault_paths:
        if not os.path.exists(vault_path):
            continue
        
        # 搜索匹配的 .md 文件
        for root, dirs, files in os.walk(vault_path):
            # 只搜索一级目录以提高速度
            for f in files:
                if f.lower() == base_name.lower():
                    full_path = os.path.join(root, f)
                    return full_path
    
    return None


def get_default_vault_paths():
    """获取默认的 Obsidian vault 路径"""
    paths = []
    
    # 从环境变量获取
    vault_env = os.environ.get('OBSIDIAN_VAULT')
    if vault_env:
        paths.append(vault_env)
    
    # 常见位置
    home = os.path.expanduser('~')
    common_paths = [
        os.path.join(home, 'Obsidian'),
        os.path.join(home, 'Documents', 'Obsidian'),
        os.path.join(home, 'Obsidian Vault'),
        'D:/Obsidian/MyIOTO',  # 用户已知的 vault 路径
    ]
    
    for p in common_paths:
        if os.path.exists(p):
            paths.append(p)
    
    # 去重
    seen = set()
    unique_paths = []
    for p in paths:
        if p not in seen:
            seen.add(p)
            unique_paths.append(p)
    
    return unique_paths


def auto_detect_obsidian_file():
    """自动检测 Obsidian 当前打开的文件"""
    try:
        # 获取活动窗口标题
        title = get_active_window_title()
        print(f"Active window title: {title}")
        
        if not is_obsidian_window(title):
            print("Obsidian is not the active window")
            return None
        
        # 提取文件名
        filename = extract_filename_from_title(title)
        if not filename:
            print(f"Could not extract filename from title: {title}")
            return None
        
        print(f"Found filename: {filename}")
        
        # 在 vault 中查找
        vault_paths = get_default_vault_paths()
        print(f"Searching in vault paths: {vault_paths}")
        
        full_path = find_file_in_vault(filename, vault_paths)
        if full_path:
            print(f"Found file at: {full_path}")
            return full_path
        else:
            print(f"File not found in vault")
            return None
            
    except Exception as e:
        print(f"Error auto-detecting file: {e}")
        return None


if __name__ == '__main__':
    result = auto_detect_obsidian_file()
    if result:
        print(result)
    else:
        print("NOT_FOUND")
        sys.exit(1)
