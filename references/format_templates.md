# Format Template Reference

This document provides examples and guidance for creating format templates used by the video-timestamp-formatter skill.

## Format Template Basics

A format template defines the desired output structure for timestamps. The template contains:
1. **Static parts** - The markdown link structure that stays the same
2. **Dynamic timestamp** - The actual time value that gets replaced

## Common Template Patterns

### Pattern 1: Simple Link

```markdown
- [ TIMESTAMP](jv://open?path=video.mp4&time=TIMESTAMP)
```

**Input:** `00:00`

**Output:**
```markdown
- [ 00:00](jv://open?path=video.mp4&time=00:00)
```

### Pattern 2: Table Cell Format

```markdown
- [ TIMESTAMP](jv://open?path=video.mp4&time=TIMESTAMP)
```

**Use case:** Replacing timestamps inside table cells while preserving table structure

**Input table:**
```markdown
| 时间  | 内容     |
| ---- | -------- |
| 00:00 | 开场介绍  |
```

**Output table:**
```markdown
| 时间                        | 内容     |
| --------------------------- | -------- |
| - [ 00:00](jv://open?path=video.mp4&time=00:00) | 开场介绍  |
```

### Pattern 3: Bilibili Format

```markdown
- [ TIMESTAMP](bilibili://video?bvid=BV1nbME6yEzN&t=TIMESTAMP)
```

**Input:** `01:39`

**Output:**
```markdown
- [ 01:39](bilibili://video?bvid=BV1nbME6yEzN&t=01:39)
```

### Pattern 4: YouTube Format

```markdown
- [ TIMESTAMP](https://youtube.com/watch?v=VIDEO_ID&t=TIMESTAMP)
```

**Input:** `02:15`

**Output:**
```markdown
- [ 02:15](https://youtube.com/watch?v=VIDEO_ID&t=02:15)
```

### Pattern 5: With Path Placeholder

```markdown
- [ TIMESTAMP](jv://open?path={path}&time=TIMESTAMP)
```

When the template contains `{path}`, it will be replaced with the actual video path if provided.

## Template Extraction Process

When you provide a format template, the skill extracts the base scheme by:

1. **Finding the timestamp** in the template using regex: `\b\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?\b`
2. **Removing the timestamp value** from both the link text and URL
3. **Creating the base scheme** with `{timestamp}` placeholder

**Example:**
```
Template: - [ 01:39](jv://open?path=video.mp4&time=01:39)
Extracted timestamp: 01:39
Base scheme: - [ {timestamp}](jv://open?path=video.mp4&time={timestamp})
```

## Timestamp Format Variations

The skill handles these input timestamp formats:

| Input Format | Example | Normalized |
|-------------|---------|------------|
| MM:SS | `00:00` | `00:00` |
| MM:SS (no padding) | `5:9` | `05:09` |
| HH:MM:SS | `01:23:45` | `01:23:45` |
| HH:MM:SS (no padding) | `1:2:3` | `01:02:03` |
| HH:MM:SS.mmm | `01:23:45.678` | `01:23:45.678` |

## Usage Examples

### Example 1: Simple List

**Template:**
```
- [ 01:39](jv://open?path=video.mp4&time=01:39)
```

**Content:**
```
- 00:00 Introduction
- 01:23 Main topic
- 02:45 Conclusion
```

**Result:**
```
- - [ 00:00](jv://open?path=video.mp4&time=00:00) Introduction
- - [ 01:23](jv://open?path=video.mp4&time=01:23) Main topic
- - [ 02:45](jv://open?path=video.mp4&time=02:45) Conclusion
```

### Example 2: Table Column

**Template:**
```
- [ 01:39](jv://open?path=video.mp4&time=01:39)
```

**Content:**
```
| 时间  | 章节       |
| ---- | ---------- |
| 00:00 | 开场       |
| 05:30 | 第二部分   |
| 10:15 | 总结       |
```

**Result:**
```
| 时间                        | 章节       |
| --------------------------- | ---------- |
| - [ 00:00](jv://open?path=video.mp4&time=00:00) | 开场       |
| - [ 05:30](jv://open?path=video.mp4&time=05:30) | 第二部分   |
| - [ 10:15](jv://open?path=video.mp4&time=10:15) | 总结       |
```

### Example 3: Paragraph with Inline Timestamps

**Template:**
```
- [ 01:39](jv://open?path=video.mp4&time=01:39)
```

**Content:**
```
视频从 00:00 开始介绍基础概念，在 03:45 进入实战演示，最后在 08:20 进行总结。
```

**Result:**
```
视频从 - [ 00:00](jv://open?path=video.mp4&time=00:00) 开始介绍基础概念，在 - [ 03:45](jv://open?path=video.mp4&time=03:45) 进入实战演示，最后在 - [ 08:20](jv://open?path=video.mp4&time=08:20) 进行总结。
```

## Best Practices

1. **Provide a clear template** - Include the full structure you want, with a sample timestamp
2. **Test with a small example first** - Verify the format before applying to large content
3. **Preserve original structure** - The skill only modifies timestamps, keeping everything else intact
4. **Review the output** - Check that the result matches your expectations
