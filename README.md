# Video Timestamp Formatter

视频笔记时间戳批量替换工具 - 根据用户指定的格式模板，将文本中的时间戳批量转换为自定义格式。

## 功能特性

- ✅ **简单直接** - 只需提供格式模板和待处理文本
- ✅ **精确替换** - 只替换时间戳，其他内容完全不变
- ✅ **格式灵活** - 支持任意自定义格式模板
- ✅ **批量处理** - 一次替换文本中的所有时间戳
- ✅ **自动补零** - 智能补零确保格式统一

## 快速开始

### 基本使用

用户会提供：
1. **格式模板** - 希望输出的格式（包含一个示例时间戳）
2. **待处理文本** - 包含时间戳的内容

**示例输入：**

```
格式模板：
- [ 01:39](jv://open?path=D:\下载\视频笔记\视频.mp4&time=01:39)

待处理文本：
| 时间  | 内容     |
| ---- | -------- |
| 00:00 | 开场介绍  |
| 01:23 | 核心概念  |
```

**处理后输出：**

```
| 时间                        | 内容     |
| --------------------------- | -------- |
| - [ 00:00](jv://open?path=视频.mp4&time=00:00) | 开场介绍  |
| - [ 01:23](jv://open?path=视频.mp4&time=01:23) | 核心概念  |
```

## 核心原理

### 1. 模板分析

从格式模板中提取：
- **时间戳值** - 例如 `01:39`
- **基础结构** - 用 `{timestamp}` 替换时间戳后的模板

**示例：**
```
模板: - [ 01:39](jv://open?path=video.mp4&time=01:39)
提取: - [ {timestamp}](jv://open?path=video.mp4&time={timestamp})
```

### 2. 批量替换

在待处理文本中：
- 查找所有符合格式的时间戳（`00:00`、`01:23:45`、`02:45:30.678`）
- 对每个时间戳应用零补全（`1:23` → `01:23`）
- 插入到基础结构中
- 替换原文本中的时间戳

### 3. 保留原样

- ✅ 保留表格结构
- ✅ 保留 Markdown 格式（**粗体**、*斜体*等）
- ✅ 保留空格和缩进
- ✅ 只替换时间戳本身

## 支持的时间戳格式

### 输入格式

- `00:00` - 分:秒
- `01:23:45` - 时:分:秒
- `01:23:45.678` - 时:分:秒.毫秒

### 输出格式

根据你提供的模板决定，例如：

```markdown
- [ 01:39](jv://open?path=视频.mp4&time=01:39)
- [ 01:39](bilibili://video?bvid=BV1nbME6yEzN&t=01:39)
- [ 01:39](https://youtube.com/watch?v=VIDEO_ID&t=01:39)
```

## 使用 Claude Code

在 Claude Code 中，直接告诉 Claude：

> 帮我把这个表格中的时间戳换成指定格式：
> ```
> - [ 01:39](jv://open?path=视频.mp4&time=01:39)
> ```
>
> ```
> | 时间  | 内容     |
> | ---- | -------- |
> | 00:00 | 开场介绍  |
> ```

Claude 会自动调用此 skill 完成替换。

## 技术实现

### Python 脚本

`scripts/timestamp_replacer.py` 提供核心功能：

```python
from scripts.timestamp_replacer import process_text

template = "- [ 01:39](jv://open?path=video.mp4&time=01:39)"
content = "| 00:00 | 开场 |\n| 01:23 | 核心 |"

result = process_text(template, content)
```

### 命令行使用

```bash
# Interactive mode
python scripts/timestamp_replacer.py

# Pipe input
echo "00:00 开场" | python scripts/timestamp_replacer.py
```

## 常见问题

**Q: 格式模板应该是什么样的？**
A: 模板包含完整的输出结构，其中有一个时间戳作为示例：
```
- [ 01:39](jv://open?path=video.mp4&time=01:39)
```

**Q: 如果我的时间戳格式不一致怎么办？**
A: 脚本会自动补零确保统一：
- `1:23` → `01:23`
- `1:2:3` → `01:02:03`

**Q: 其他内容会被修改吗？**
A: 不会。只有时间戳会被替换，其他所有内容（表格结构、Markdown 格式、文字内容）都原样保留。

**Q: 如何处理表格中的时间戳？**
A: 直接提供整个表格内容即可，脚本会逐行处理并保持表格格式。

## 文件结构

```
video-timestamp-formatter/
├── SKILL.md                    # Skill 主文档
├── README.md                   # 本文件
├── scripts/
│   └── timestamp_replacer.py   # 替换脚本
└── references/
    └── format_templates.md     # 格式模板参考
```

## 测试验证

已在以下场景测试通过：
- ✅ 表格时间戳替换
- ✅ 粗体/斜体格式保留
- ✅ 中文内容兼容
- ✅ 零补全功能
