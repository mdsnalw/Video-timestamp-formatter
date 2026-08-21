# Timestamp Format Reference

This document provides detailed specifications for timestamp formats supported by the video-timestamp-formatter skill.

## Supported Input Formats

### 1. MM:SS (Minutes:Seconds)
- **Pattern**: `\b\d{1,2}:\d{2}\b`
- **Examples**:
  - `00:00` → valid
  - `1:23` → valid
  - `59:59` → valid (maximum)
  - `60:00` → invalid (corrected to `01:00:00`)
  - `99:99` → invalid (corrected to `01:40:39`)

### 2. HH:MM:SS (Hours:Minutes:Seconds)
- **Pattern**: `\b\d{1,2}:\d{2}:\d{2}\b`
- **Examples**:
  - `00:00:00` → valid
  - `1:00:00` → valid
  - `23:59:59` → valid (maximum)
  - `24:00:00` → invalid (capped to `23:59:59`)

### 3. HH:MM:SS.mmm (With Milliseconds)
- **Pattern**: `\b\d{1,2}:\d{2}:\d{2}\.\d+\b`
- **Examples**:
  - `01:23:45.678` → valid
  - `0:00:00.500` → valid
  - `01:23:45.123456` → valid (arbitrary precision)

## Normalization Rules

### Zero-Padding
All timestamps are normalized to consistent zero-padding:
- Hours: 2 digits (01, 02, ..., 23)
- Minutes: 2 digits (00, 01, ..., 59)
- Seconds: 2 digits (00, 01, ..., 59)

**Examples:**
- `1:23:45` → `01:23:45`
- `0:00:00` → `00:00:00`
- `12:3:5` → `12:03:05`

### Overflow Correction
Invalid values are corrected by carrying overflow to higher units:

**Seconds overflow:**
- `01:23:60` → `01:24:00` (60 seconds = 1 minute)
- `01:23:99` → `01:24:39` (99 seconds = 1 minute 39 seconds)

**Minutes overflow:**
- `01:99:00` → `02:39:00` (99 minutes = 1 hour 39 minutes)
- `00:120:00` → `02:00:00` (120 minutes = 2 hours)

**Hours overflow:**
- `25:00:00` → `23:59:59` (capped to maximum)

### Combined Corrections
Multiple corrections are applied in sequence (seconds → minutes → hours):

**Example:**
- `00:120:90` → `02:01:30`
  1. 90 seconds → 1 minute 30 seconds → `00:121:30`
  2. 121 minutes → 2 hours 1 minute → `02:01:30`

## Exclusion Rules

Timestamps are excluded from conversion in these contexts:

### 1. Chinese Context
Timestamps preceded by Chinese characters are excluded to avoid false positives:

**Excluded:**
- `第1章` (Chapter 1)
- `版本2.0` (version 2.0)
- `步骤3:` (Step 3)

**Pattern:** `[一-鿿]\d` (Chinese character followed by digit)

### 2. Version Numbers
Standard semantic versioning patterns are excluded:

**Excluded:**
- `v1.2.3`
- `2.0.1`
- `1.2.3.4`

**Pattern:** `\d+\.\d+\.\d+`

### 3. Dates
ISO date formats are excluded:

**Excluded:**
- `2024-01-15`
- `2024/01/15`
- `2024.01.15`

**Pattern:** `\d{4}[-/.]\d{2}[-/.]\d{2}`

### 4. Code Blocks
Timestamps inside markdown code blocks are excluded:

**Excluded:**
```
```python
timestamp = "01:23:45"
```
```

### 5. Inline Code
Timestamps inside inline code are excluded:

**Excluded:** `` `01:23:45` ``

### 6. Already Formatted
Timestamps already part of markdown links are excluded:

**Excluded:** `[01:23:45](jv://open?path=...)`

## Output Format

### Default Format
```markdown
- [ 01:39](jv://open?path=D:\下载\视频笔记\视频.mp4&time=01:39)
```

### Custom URI Schemes
The output format is controlled by the `--uri-scheme` parameter:

**Bilibili style:**
```bash
--uri-scheme "bilibili://video?bvid=BV1nbME6yEzN&t={timestamp}"
```
Output: `- [ 01:39](bilibili://video?bvid=BV1nbME6yEzN&t=01:39)`

**YouTube style:**
```bash
--uri-scheme "https://youtube.com/watch?v=VIDEO_ID&t={timestamp}"
```
Output: `- [ 01:39](https://youtube.com/watch?v=VIDEO_ID&t=01:39)`

**Custom player:**
```bash
--uri-scheme "myplayer://open?file={path}&time={timestamp}"
```
Output: `- [ 01:39](myplayer://open?file=D:\video.mp4&time=01:39)`

### Placeholders

- `{timestamp}`: Replaced with the normalized timestamp
- `{path}`: Replaced with the video file path (if using `--path-pattern`)

## Edge Cases

### Ambiguous Formats
**Input:** `1:2:3`
**Interpretation:** `01:02:03` (HH:MM:SS)
**Note:** The script treats single-digit values as valid (e.g., `1:2:3` is valid)

### Missing Leading Zero
**Input:** `0:5:9`
**Normalized:** `00:05:09`

### Large Values
**Input:** `999:999:999`
**Corrected:** `23:59:59` (capped to maximum)

### Empty Input
**Input:** `:::`
**Result:** No match (not a valid timestamp)

### Mixed Formats in Same File
The script handles mixed formats in the same file:

**Input:**
```
00:00 - Introduction
1:23:45 - Deep dive
59:59 - Summary
```

**Output:**
```
- [ 00:00](jv://...)
- [ 01:23:45](jv://...)
- [ 00:59:59](jv://...)
```

## Validation

### Valid Timestamp Checklist
A timestamp is considered valid if:
- [x] Matches one of the supported patterns
- [x] Not in an exclusion context
- [x] Hours: 0-23 (after correction)
- [x] Minutes: 0-59 (after correction)
- [x] Seconds: 0-59 (after correction)
- [x] Milliseconds: any number of digits (optional)

### Common Mistakes

**Too many colons:**
- `1:2:3:4` → No match (only 2-3 colons supported)

**Missing colons:**
- `010203` → No match (colons required)

**Non-numeric values:**
- `01:ab:45` → No match (letters not allowed)
- `01:23:ab` → No match (letters not allowed)

**Spaces in timestamp:**
- `01 :23:45` → No match (no spaces allowed)
- `01: 23:45` → No match (no spaces allowed)
