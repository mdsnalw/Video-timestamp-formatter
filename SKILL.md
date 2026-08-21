---
name: video-timestamp-formatter
description: This skill should be used when users need to replace video timestamps in specific text content (e.g., table cells, paragraphs) with a custom markdown link format template. The skill preserves all other content unchanged and only modifies the timestamp values according to the user-provided format template.
---

# Video Timestamp Formatter

This skill replaces video timestamps in user-provided text content with formatted markdown links based on a user-specified template.

## Purpose

Video notes often contain timestamps (e.g., `00:00`, `01:23`, `02:45:30`) in various formats. This skill allows users to provide:
1. A **format template** defining the desired output structure
2. **Text content** containing timestamps to be replaced

The skill then converts only the timestamps while preserving all other content exactly as-is.

## When to Use

Use this skill when:
- Replacing timestamps in a specific text block (table, paragraph, list)
- Converting raw timestamps to custom markdown link format
- User provides explicit format template and content to modify
- Need to preserve exact formatting of surrounding content

## Core Workflow

### Step 1: Receive User Input

User will provide:
1. **Format template** - The desired output format for timestamps
2. **Text content** - The content containing timestamps to replace

**Example input:**
```
Format template:
[ 01:39](jv://open?path=D:\下载\视频笔记\Obsidian笔记\效率笔记→Codex插件实现浏览器自动竞品数据抓取%20%20BV1nbME6yEzN%20星球哥AI.mp4&time=01:39)

Text content:
| 时间    | 内容                                                                  |
| ----- | ------------------------------------------------------------------- |
| 00:00 | 开场：介绍 Codex 控制 Chrome 的场景                                      |
| 00:50 | 原理概述：Codex 通过插件与 Chrome 通信                                     |
```

### Step 2: Analyze the Format Template

Extract the URI scheme pattern from the template:

1. **Identify the static parts** - Everything except the timestamp value
2. **Identify the timestamp placeholder** - The actual time value in the template
3. **Extract the pattern** - Use regex to locate the timestamp in the template

**Template analysis example:**
```
Template: - [ 01:39](jv://open?path=...&time=01:39)
Pattern:  - [ TIMESTAMP](jv://open?path=...&time=TIMESTAMP)
```

### Step 3: Extract Base URI Scheme

From the template, extract the base URI by:
1. Removing the timestamp value from the link text `[ 01:39]` → `[ TIMESTAMP]`
2. Removing the timestamp value from the URL `&time=01:39` → `&time=TIMESTAMP`
3. Result: Base scheme = `- [ {timestamp}](jv://open?path=...&time={timestamp})`

### Step 4: Replace Timestamps in Content

**重要**：时间戳可能出现在多种格式中，必须全部处理：

1. **反引号包裹**：`` `00:00` ``（字幕格式）
2. **表格单元格**：`| 00:00 | 内容 |`（表格格式）
3. **纯文本**：`00:00`（段落中的时间戳）

For each timestamp found in the content:
1. **Search for timestamps** using pattern `\b\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?\b`
2. **For each timestamp found**:
   - Extract the timestamp value
   - Apply zero-padding normalization (see Format Normalization below)
   - Insert into the base URI scheme
   - Replace the original timestamp with the formatted link
3. **Preserve all other content** exactly as-is

**关键规则**：
- 表格中的时间戳位于 `|` 分隔符之间，必须保留表格结构
- 替换时保持表格的对齐格式
- 不要遗漏任何位置的时间戳

### Step 5: Return Modified Content

Return the text with timestamps replaced, maintaining:
- Original line breaks
- Original spacing
- Original table formatting
- Original markdown syntax
- Everything except the timestamps themselves

## Format Normalization

Apply these normalization rules when inserting timestamps into the template:

### Zero-Padding
Ensure consistent formatting:
- Hours: 2 digits (01, 02, ..., 23)
- Minutes: 2 digits (00, 01, ..., 59)
- Seconds: 2 digits (00, 01, ..., 59)

**Examples:**
- `1:23:45` → `01:23:45`
- `0:5:9` → `00:05:09`
- `12:3:5` → `12:03:05`

### Timestamp Variations
Handle different input formats:
- `00:00` → stays `00:00`
- `1:23` → stays `01:23`
- `02:45:30` → stays `02:45:30`
- `2:45:30` → becomes `02:45:30`

## Implementation

### Simple Regex Replacement

Use this straightforward approach:

```python
import re

def normalize_timestamp(ts: str) -> str:
    """Normalize timestamp to HH:MM:SS or MM:SS format with zero-padding."""
    parts = ts.split(':')

    # Check for milliseconds
    has_ms = '.' in parts[-1]
    if has_ms:
        parts[-1], ms = parts[-1].split('.', 1)
    else:
        ms = None

    # Convert to integers
    nums = [int(p) for p in parts]

    # Pad to 3 elements (HH:MM:SS)
    while len(nums) < 3:
        nums.insert(0, 0)

    hours, minutes, seconds = nums

    # Format with zero-padding
    if hours > 0:
        result = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    else:
        result = f"{minutes:02d}:{seconds:02d}"

    if ms:
        result += f".{ms}"

    return result

def replace_timestamps(content: str, template: str) -> str:
    """
    Replace all timestamps in content with formatted links.
    Supports multiple timestamp formats:
    - Backtick wrapped: `00:00`
    - Table cells: | 00:00 |
    - Plain text: 00:00
    """
    # Extract the base scheme from template
    ts_match = re.search(r'\b(\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?)\b', template)
    if not ts_match:
        raise ValueError("No timestamp found in template")

    template_ts = ts_match.group(1)
    base_scheme = template.replace(template_ts, '{timestamp}')

    def replace_match(match):
        raw_ts = match.group(1)
        normalized = normalize_timestamp(raw_ts)
        return base_scheme.format(timestamp=normalized)

    # Strategy 1: Replace backtick-wrapped timestamps first
    result = re.sub(
        r'`(\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?)`',
        replace_match,
        content
    )

    # Strategy 2: Replace table cell timestamps
    def replace_table_cell(match):
        full_match = match.group(0)
        ts = match.group(1)
        normalized = normalize_timestamp(ts)
        formatted_link = base_scheme.format(timestamp=normalized)
        return full_match.replace(f'| {ts} ', f'| {formatted_link} ')

    result = re.sub(r'\| (\d{1,2}:\d{2}) \|', replace_table_cell, result)

    # Strategy 3: Replace any remaining plain timestamps
    result = re.sub(
        r'\b(\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?)\b',
        replace_match,
        result
    )

    return result
```

### In-Place Table Update

For table content, process each row individually:

```python
def update_table_timestamps(table_content: str, template: str) -> str:
    lines = table_content.split('\n')
    result = []

    for line in lines:
        # Check if this line contains a timestamp
        if re.search(r'\b\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?\b', line):
            # Replace timestamp in this line
            updated = replace_timestamps(line, template)
            result.append(updated)
        else:
            # Keep unchanged
            result.append(line)

    return '\n'.join(result)
```

## Examples

### Example 1: Simple Table Update

**Input:**
```
Format: - [ 01:39](jv://open?path=video.mp4&time=01:39)

Content:
| 时间  | 内容           |
| ---- | -------------- |
| 00:00 | 开场介绍         |
| 01:23 | 核心概念讲解      |
```

**Output:**
```
| 时间           | 内容           |
| -------------- | -------------- |
| [ 00:00](jv://open?path=video.mp4&time=00:00) | 开场介绍         |
| [ 01:23](jv://open?path=video.mp4&time=01:23) | 核心概念讲解      |
```

### Example 2: Mixed Format Timestamps

**Input:**
```
Format: - [ 01:39](jv://open?path=video.mp4&time=01:39)

Content:
| 时间    | 内容        |
| ----- | ----------- |
| 0:00   | 第一部分      |
| 1:2:3  | 第二部分      |
| 10:20  | 第三部分      |
```

**Output:**
```
| 时间           | 内容        |
| -------------- | ----------- |
| [ 00:00](jv://open?path=video.mp4&time=00:00) | 第一部分      |
| [ 01:02:03](jv://open?path=video.mp4&time=01:02:03) | 第二部分      |
| [ 10:20](jv://open?path=video.mp4&time=10:20) | 第三部分      |
```

### Example 3: Preserving Complex Formatting

**Input:**
```
Format: - [ 01:39](jv://open?path=video.mp4&time=01:39)

Content:
| 时间    | 内容                                                                  |
| ----- | ------------------------------------------------------------------- |
| 00:00 | 开场：介绍 ***Codex 控制 Chrome 的场景***，面向产***品/运营同学减少重复性数据摘取工作***          |
```

**Output (note: bold text preserved):**
```
| 时间           | 内容                                                                  |
| -------------- | ------------------------------------------------------------------- |
| [ 00:00](jv://open?path=video.mp4&time=00:00) | 开场：介绍 ***Codex 控制 Chrome 的场景***，面向产***品/运营同学减少重复性数据摘取工作***          |
```

### Example 4: Subtitle Format (Backtick Wrapped)

**Input:**
```
Format: [ 01:39](jv://open?path=video.mp4&time=01:39)

Content:
`00:00` 嘿我是AI共生阁的阁主
`00:01` 好久不见
`00:04` 一个白天上班的人只用碎片时间加AI
```

**Output:**
```
[ 00:00](jv://open?path=video.mp4&time=00:00) 嘿我是AI共生阁的阁主
[ 00:01](jv://open?path=video.mp4&time=00:01) 好久不见
[ 00:04](jv://open?path=video.mp4&time=00:04) 一个白天上班的人只用碎片时间加AI
```

## Key Principles

1. **Minimal changes**: Only replace the timestamp values
2. **Preserve everything**: All formatting, spacing, and structure remains unchanged
3. **Template-driven**: User provides the exact format template to follow
4. **Simple and predictable**: No complex exclusions or context-aware logic needed

## Troubleshooting

**Template format not recognized:**
- Verify the template contains a timestamp in standard format (HH:MM:SS or MM:SS)
- Check that the timestamp is not already in markdown link format

**Wrong content modified:**
- This skill should only be applied to the specific text content provided by the user
- Do not scan entire files; only process the provided text block

**Format not matching:**
- Ensure the base URI scheme is correctly extracted from the template
- Verify the `{timestamp}` placeholder is inserted correctly

## Script Implementation

For automated execution, use `scripts/timestamp_replacer.py`. The script provides:

1. **Interactive mode** - Prompts for template and content
2. **Simple function API** - `process_text(template, content)` for direct use
3. **Minimal dependencies** - Only uses Python standard library

See `references/format_templates.md` for template examples and usage patterns.
