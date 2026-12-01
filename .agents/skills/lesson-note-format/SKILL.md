---
name: lesson-note-format
description: >-
  Use this skill whenever creating a new .md note or lesson note file in this project.
  Ensures every .md note starts with the "建立日期" and "重點摘要" sections at the top.
---

# Lesson Note Format

每次在本專案建立新的 `.md` 筆記檔時，檔案最上方（於主標題之前或緊接於檔案開頭）必須包含以下兩個區塊：**建立日期** 與 **重點摘要**。

## 必要開頭格式

```markdown
## 建立日期

YYYY-MM-DD

## 重點摘要

- 重點一
- 重點二
- 重點三

---
```

## 格式規範

1. **建立日期**：使用 `YYYY-MM-DD` 格式填入實際建立日期（例如 `2026-11-25`）。
2. **重點摘要**：以條列式（bullet points）簡潔整理該篇筆記的核心重點（建議 2–5 點）。
3. **區塊位置**：這兩個區塊必須位於 `.md` 筆記檔的最上方，其後再接續筆記主標題與詳細內容。
4. **適用範圍**：適用於所有在本專案新建的 `.md` 筆記檔（不含 `README.md`、`GEMINI.md` 等專案設定或說明文件，除非使用者明確指定）。
