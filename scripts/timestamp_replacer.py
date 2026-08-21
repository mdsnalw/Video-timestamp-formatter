#!/usr/bin/env python3
"""
Simple Timestamp Replacer
Replaces timestamps in provided text content with a user-specified format template.

Usage:
  python timestamp_replacer.py
  (Interactive GUI mode)
"""

import re
import sys
import os
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import time

# Add scripts directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _resource_path(filename: str) -> str:
    """Resolve path to a bundled resource. Works in both dev and PyInstaller builds.

    PyInstaller unpacks data files into sys._MEIPASS at runtime. In dev (running
    the .py directly), resources live at the project root, which is the parent of
    the scripts/ directory containing this file.
    """
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), filename)


def extract_template_timestamp(template: str) -> tuple[str, str]:
    """
    Extract the timestamp value from the format template.
    Returns both the display timestamp (MM:SS) and URL timestamp (MM:SS.000).

    Args:
        template: Format template containing a timestamp

    Returns:
        Tuple of (display_timestamp, url_timestamp)

    Raises:
        ValueError: If no timestamp found in template
    """
    # 只支持 MM:SS 格式：04:23, 4:23
    match = re.search(r'\b(\d{1,2}:\d{2})\b', template)
    if not match:
        raise ValueError("No timestamp found in template. Please provide a template with a valid MM:SS format timestamp (e.g., \"00:00\" or \"01:23\").")
    display_ts = match.group(1)
    url_ts = normalize_timestamp(display_ts)
    return display_ts, url_ts


def create_base_scheme(template: str, display_ts: str, url_ts: str) -> str:
    """
    Create base scheme by replacing template timestamps with placeholders.
    Replaces display timestamp (MM:SS) with {display_ts} and URL timestamp (MM:SS.000) with {timestamp}.

    Args:
        template: Original format template
        display_ts: The display timestamp (MM:SS) extracted from template
        url_ts: The URL timestamp (MM:SS.000) extracted from template

    Returns:
        Base scheme with {display_ts} and {timestamp} placeholders
    """
    result = template.replace(display_ts, '{display_ts}')
    result = result.replace(url_ts, '{timestamp}')
    return result


def normalize_timestamp(ts: str) -> str:
    """
    Normalize timestamp to consistent zero-padded format.
    Returns MM:SS.000 format (with milliseconds for URL parameter).

    Args:
        ts: Raw timestamp string (e.g., "00:01", "02:59", "07:29")

    Returns:
        Normalized timestamp (e.g., "00:01.000", "02:59.000", "07:29.000")
    """
    # 先检查是否有毫秒
    has_ms = '.' in ts
    if has_ms:
        ts_part, ms = ts.split('.', 1)
    else:
        ts_part = ts
        ms = '000'
    
    # 分割时间部分
    parts = ts_part.split(':')
    
    # 转换为整数
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        # 如果转换失败，返回原样
        return ts
    
    # 根据数字的长度进行处理
    if len(nums) == 2:
        # MM:SS 格式
        minutes, seconds = nums
        hours, minutes = divmod(minutes, 60)
        
        if hours > 0:
            result = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            result = f"{minutes:02d}:{seconds:02d}"
    else:
        result = ts
    
    # 确保毫秒是3位数
    if len(ms) < 3:
        ms = ms.ljust(3, '0')
    elif len(ms) > 3:
        ms = ms[:3]
    
    result += f".{ms}"
    
    return result

def url_encode_spaces(path: str) -> str:
    """
    URL encode spaces in a path, replacing spaces with %20.
    Other characters are left unchanged.

    Args:
        path: The file path to encode

    Returns:
        Encoded path with spaces replaced by %20
    """
    return path.replace(' ', '%20')


def replace_timestamps(content: str, base_scheme: str) -> str:
    """
    Replace all timestamps in content with formatted links.
    Supports MM:SS format timestamps:
    - Backtick wrapped: `00:00`
    - Table cells: | 00:00 |
    - Plain text: 00:00
    Skips Frontmatter section (between --- markers)
    """
    # Split content into parts: frontmatter and main content
    lines = content.split('\n')
    in_frontmatter = False
    frontmatter_end_idx = 0
    
    # Find frontmatter boundaries
    for i, line in enumerate(lines):
        if line.strip() == '---':
            if not in_frontmatter:
                in_frontmatter = True
            else:
                frontmatter_end_idx = i + 1
                break
    
    # Separate frontmatter and main content
    frontmatter_lines = lines[:frontmatter_end_idx] if frontmatter_end_idx > 0 else []
    main_content_lines = lines[frontmatter_end_idx:]
    
    # Process only main content
    main_content = '\n'.join(main_content_lines)
    
    def replace_match(match):
        raw_ts = match.group(1)
        normalized_ts = normalize_timestamp(raw_ts)
        display_ts = normalized_ts[:5]  # 只取MM:SS部分用于显示
        return base_scheme.format(timestamp=normalized_ts, display_ts=display_ts)

    # Strategy 1: Replace backtick-wrapped timestamps first (MM:SS format)
    result = re.sub(
        r'`(\d{1,2}:\d{2})`',
        replace_match,
        main_content
    )

    # Strategy 2: Replace table cell timestamps (| HH:MM |)
    def replace_table_cell(match):
        full_match = match.group(0)
        ts = match.group(1)
        normalized_ts = normalize_timestamp(ts)
        display_ts = normalized_ts[:5]
        formatted_link = base_scheme.format(timestamp=normalized_ts, display_ts=display_ts)
        # Replace only the timestamp value, keep the table delimiters
        return full_match.replace(f'| {ts} |', f'| {formatted_link} |')

    result = re.sub(r'\| (\d{1,2}:\d{2}) \|', replace_table_cell, result)

    # Strategy 3: Replace any remaining plain timestamps (MM:SS), but skip those already in links
    def smart_replace(match):
        raw_ts = match.group(1)
        # Get the full context around the match to check if it's in a link
        start = max(0, match.start() - 50)
        end = min(len(result), match.end() + 50)
        
        before_text = result[:match.start()]
        after_text = result[match.end():]
        
        # Count the brackets before the timestamp
        open_brackets_before = before_text.count('[')
        close_brackets_before = before_text.count(']')
        open_parens_before = before_text.count('(')
        close_parens_before = before_text.count(')')
        
        # If we're inside a link structure, don't replace
        if open_brackets_before > close_brackets_before or open_parens_before > close_parens_before:
            return match.group(0)
        
        # Also check if the timestamp is after "time=" in a URL
        if 'time=' in before_text[-20:]:
            return match.group(0)
        
        # Otherwise, replace it
        normalized_ts = normalize_timestamp(raw_ts)
        display_ts = normalized_ts[:5]
        return base_scheme.format(timestamp=normalized_ts, display_ts=display_ts)

    # Replace plain MM:SS timestamps with the smart check
    result = re.sub(
        r'\b(\d{1,2}:\d{2})\b',
        smart_replace,
        result
    )

    # Recombine frontmatter and processed main content
    if frontmatter_lines:
        final_result = '\n'.join(frontmatter_lines) + '\n' + result
    else:
        final_result = result
    
    return final_result


def generate_default_template(video_path: str) -> str:
    """
    Generate default format template from video file path.
    The template will be in the format: [MM:SS](jv://open?path=encoded_path&time=MM:SS.000)

    Args:
        video_path: The video file path

    Returns:
        Default format template
    """
    encoded_path = url_encode_spaces(video_path)
    template = f"[00:00](jv://open?path={encoded_path}&time=00:00.000)"
    return template

def process_text(template: str, content: str) -> str:
    """
    Main processing function.

    Args:
        template: Format template (e.g., "- [ 01:39](jv://...&time=01:39)")
        content: Text content to process

    Returns:
        Content with timestamps replaced
    """
    # Extract timestamp from template
    display_ts, url_ts = extract_template_timestamp(template)

    # Create base scheme
    base_scheme = create_base_scheme(template, display_ts, url_ts)

    # Replace timestamps in content
    result = replace_timestamps(content, base_scheme)

    return result


class TimestampFormatterGUI:
    """GUI应用程序类"""
    
    def __init__(self, root):
        """初始化GUI界面"""
        self.root = root
        self.root.title("Video Timestamp Formatter")
        self.root.geometry("700x600")

        # Set the window icon so taskbar / Alt-Tab / title bar match the exe icon.
        # Silently keep the default icon if anything goes wrong (missing file, etc.).
        try:
            self.root.iconphoto(False, tk.PhotoImage(file=_resource_path("app_icon.png")))
        except Exception:
            pass

        # 创建主框架
        self.main_frame = ttk.Frame(root, padding="20")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(4, weight=1)

        # 初始化单文件处理界面
        self.setup_single_file_tab()

        # 尝试自动检测 Obsidian 当前打开的文件
        self.auto_detect_obsidian_file()
    
    def setup_single_file_tab(self):
        """设置单文件处理界面"""
        frame = self.main_frame
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(6, weight=1)
        
        # 步骤1：输入视频文件路径
        ttk.Label(frame, text="请输入视频文件的完整路径。", 
                  font=("Microsoft YaHei", 12, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        video_path_frame = ttk.Frame(frame)
        video_path_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        video_path_frame.columnconfigure(0, weight=1)
        
        self.video_path_entry = tk.Entry(video_path_frame, font=("Microsoft YaHei", 10))
        self.video_path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(video_path_frame, text="粘贴", command=lambda: self.paste_to_entry(self.video_path_entry)).grid(row=0, column=1)
        
        # 步骤2：输入Markdown文件路径
        ttk.Label(frame, text="请输入需要替换时间戳格式的 Markdown 文档的路径。", 
                  font=("Microsoft YaHei", 11)).grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        file_frame = ttk.Frame(frame)
        file_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        file_frame.columnconfigure(0, weight=1)
        
        self.single_file_path_entry = tk.Entry(file_frame, font=("Microsoft YaHei", 10))
        self.single_file_path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        ttk.Button(file_frame, text="粘贴", command=lambda: self.paste_to_entry(self.single_file_path_entry)).grid(row=0, column=1)
        
        # 处理按钮
        ttk.Button(frame, text="开始处理", command=self.process_single_file).grid(row=4, column=0, pady=(0, 20))
        
        # 结果显示区域
        ttk.Label(frame, text="处理结果：", 
                  font=("Microsoft YaHei", 11)).grid(
            row=5, column=0, sticky=tk.W, pady=(0, 5))
        
        self.single_result_text = scrolledtext.ScrolledText(
            frame, wrap=tk.WORD, height=10, font=("Microsoft YaHei", 9))
        self.single_result_text.grid(row=6, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
    
    def paste_to_entry(self, entry_widget):
        """将剪贴板内容粘贴到输入框"""
        try:
            clipboard_content = self.root.clipboard_get()
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, clipboard_content)
        except Exception as e:
            messagebox.showwarning("提示", "剪贴板为空或无法获取内容！")

    def auto_detect_obsidian_file(self):
        """自动检测 Obsidian 当前打开的 Markdown 文件并填充路径"""
        try:
            from auto_detect_obsidian import auto_detect_obsidian_file
            # 先尝试直接检测
            detected_path = auto_detect_obsidian_file()
            if detected_path:
                self.root.after(100, lambda: self._insert_detected_path(detected_path))
                return

            # 如果直接检测失败，尝试使用快捷键复制路径
            self.root.after(200, self._try_copy_path_via_keyboard_shortcut)
        except Exception as e:
            # 显示错误提示
            self.root.after(100, lambda: self.show_error_notice(f"自动检测失败: {str(e)}"))
            pass

    def _try_copy_path_via_keyboard_shortcut(self):
        """使用快捷键复制 Obsidian 文档路径"""
        try:
            import pyautogui
            import pygetwindow as pgw

            # 查找 Obsidian 窗口
            obsidian_windows = pgw.getWindowsWithTitle('Obsidian')
            if not obsidian_windows:
                self.root.after(50, self.show_detection_failed_notice)
                return

            # 获取最前端的 Obsidian 窗口
            active_window = None
            for win in obsidian_windows:
                if win.isActive:
                    active_window = win
                    break

            if not active_window:
                self.root.after(50, self.show_detection_failed_notice)
                return

            # 确保 Obsidian 窗口在前台（不窃取焦点）
            # 模拟快捷键 Alt+Ctrl+K 复制路径
            pyautogui.PAUSE = 0.1
            pyautogui.hotkey('alt', 'ctrl', 'k')

            # 等待剪贴板更新
            time.sleep(0.5)

            # 从剪贴板获取路径
            try:
                clipboard_content = self.root.clipboard_get()
                if clipboard_content and clipboard_content.endswith('.md'):
                    self.root.after(100, lambda: self._insert_detected_path(clipboard_content.strip()))
                    return
            except:
                pass

            # 剪贴板为空或无效，尝试其他方法
            self.root.after(50, self.show_detection_failed_notice)

        except ImportError:
            # pyautogui 不可用，尝试其他方式
            self.root.after(50, self.show_detection_failed_notice)
        except Exception as e:
            self.root.after(50, lambda: self.show_error_notice(f"快捷键检测失败: {str(e)}"))
            pass

    def _insert_detected_path(self, path):
        """插入检测到的路径并显示成功提示"""
        try:
            # 清空当前内容并插入检测到的路径
            self.single_file_path_entry.delete(0, tk.END)
            self.single_file_path_entry.insert(0, path)
            # 显示提示
            self.show_auto_detect_notice(path)
        except Exception as e:
            self.show_error_notice(f"插入路径失败: {str(e)}")

    def show_auto_detect_notice(self, path):
        """显示自动检测成功提示"""
        try:
            # 创建临时标签显示状态
            label = ttk.Label(
                self.main_frame,
                text=f"✓ 已自动识别: {os.path.basename(path)}",
                foreground="green",
                font=("Microsoft YaHei", 9)
            )
            label.grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
            # 5秒后移除提示
            self.root.after(5000, label.destroy)
        except Exception:
            pass

    def show_detection_failed_notice(self):
        """显示检测失败提示"""
        try:
            label = ttk.Label(
                self.main_frame,
                text="⚠ 未检测到 Obsidian 当前文档，请手动输入路径",
                foreground="orange",
                font=("Microsoft YaHei", 9)
            )
            label.grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
            self.root.after(5000, label.destroy)
        except Exception:
            pass

    def show_error_notice(self, message):
        """显示错误提示"""
        try:
            label = ttk.Label(
                self.main_frame,
                text=f"✗ {message}",
                foreground="red",
                font=("Microsoft YaHei", 9)
            )
            label.grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
            self.root.after(5000, label.destroy)
        except Exception:
            pass
    
    def process_single_file(self):
        """处理单文件"""
        video_path = self.video_path_entry.get().strip()
        file_path = self.single_file_path_entry.get().strip()
        
        if not video_path:
            messagebox.showerror("错误", "请输入视频文件路径！")
            return
        
        if not file_path:
            messagebox.showerror("错误", "请输入 Markdown 文件路径！")
            return
        
        if not os.path.exists(video_path):
            messagebox.showerror("错误", "视频文件不存在！")
            return
        
        if not os.path.isfile(video_path):
            messagebox.showerror("错误", "视频路径不是文件！")
            return
        
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "Markdown 文件不存在！")
            return
        
        if not os.path.isfile(file_path):
            messagebox.showerror("错误", "Markdown 路径不是文件！")
            return
        
        try:
            # 自动生成格式模板
            template = generate_default_template(video_path)
            
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 处理内容
            result = process_text(template, content)

            # 直接保存结果到原文件，不再生成 .bak 备份
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(result)

            # 显示结果
            self.single_result_text.delete("1.0", tk.END)
            self.single_result_text.insert("1.0", result)

            # 显示完成通知
            messagebox.showinfo("完成", "处理完成！\n文件已更新")
            
            # 自动退出程序
            self.root.destroy()
            
        except Exception as e:
            messagebox.showerror("错误", f"处理失败：{str(e)}")


def main():
    """启动GUI应用程序"""
    root = tk.Tk()
    app = TimestampFormatterGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
