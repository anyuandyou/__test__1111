## 建立日期

2026-12-15

## 重點摘要

- `01_data_cleaning.ipynb` 將 `Intakes.csv` 與 `Outcomes.csv` 兩張原始表，依 `animal_id` 與時間先後合併成「一次入所對應一次離所」的分析表。
- 先統一時間格式並轉成 Austin 時區，再用 `merge_asof(direction='backward')` 替每筆離所紀錄配對最近一次入所。
- 同一筆入所只保留最早離所，計算 `Days_in_Shelter`，並建立 `Adopted`、`Long_Stay`（停留 > 30 天）兩個目標欄位。
- 清理 `outcome_type` 缺失與負數年齡，性別缺失補 `Unknown`。
- 最後輸出 `Pet_Adoption_Merged.csv`，供 `02_data_cleaning.ipynb` 進行 EDA 與建模。

---

# 01_data_cleaning.ipynb 說明

## 1. 目的

此 notebook 是資料管線的第一階段，負責把收容所原始的「入所紀錄（Intakes）」與「離所紀錄（Outcomes）」整合成可供機器學習使用的寬表。重點在於：

1. 正確處理日期時間與時區。
2. 把每筆離所結果對應到正確的那一次入所。
3. 計算動物在收容所的停留天數。
4. 建立兩個預測目標：`Adopted` 與 `Long_Stay`。

## 2. 執行流程

| Cell | 內容 |
|---|---|
| 0–3 | 掛載 Google Drive、設定資料夾路徑、匯入套件、設定繪圖風格 |
| 4 | 讀取 `Intakes.csv`、`Outcomes.csv`，檢視筆數與欄位 |
| 5–7 | 日期時間解析：入所時間用 `pd.to_datetime`；離所時間以 `format='mixed'`、`utc=True` 解析後轉為 `America/Chicago` 時區 |
| 8 | 合併兩張表並計算停留天數 |
| 9 | 資料品質檢查（缺失值、重複、停留天數統計） |
| 10 | 清理無法判斷結果的紀錄與負數年齡，建立目標欄位 |
| 11 | 建立模型特徵清單 `X` 與兩個目標 `y_adopted`、`y_long_stay` |
| 12 | 輸出 `Pet_Adoption_Merged.csv` |

## 3. 合併邏輯（核心）

Cell 8 的流程如下：

1. 複製 `intakes_clean`、`outcomes_clean`，避免改動原始資料。
2. 將兩表的 `animal_id` 轉為字串、去除前後空白，並把空字串改為 `pd.NA`。
3. 移除缺少 `animal_id` 或日期的紀錄。
4. 依日期與 `animal_id` 排序。
5. 使用 `pd.merge_asof`：

```python
merged = pd.merge_asof(
    outcomes_merge,
    intakes_merge,
    left_on='outcome_datetime',
    right_on='intake_datetime',
    by='animal_id',
    direction='backward',
    suffixes=('_outcome', '_intake')
)
```

`direction='backward'` 代表：對每筆離所紀錄，往回找同一隻動物「最近一次、且不晚於離所時間」的入所紀錄。

6. 只保留成功配對的資料（`intake_datetime` 非空）。
7. 同一組 `animal_id + intake_datetime` 只保留最早的離所紀錄：

```python
matched = matched.drop_duplicates(
    subset=['animal_id', 'intake_datetime'],
    keep='first'
)
```

8. 計算停留天數：

```python
matched['Days_in_Shelter'] = (
    matched['outcome_datetime'] - matched['intake_datetime']
).dt.total_seconds() / 86400
```

## 4. 清理規則

Cell 10 的處理項目：

| 規則 | 說明 |
|---|---|
| `outcome_type` 缺失 | 直接刪除，因為無法判斷結果 |
| 負數年齡 | 以正規表示式 `^-\d+\s*(year|month|week|day)s?$` 找出並刪除 |
| `sex_upon_intake` 缺失 | 補為 `Unknown` |
| `Adopted` | `outcome_type` 轉小寫後等於 `adoption` 記為 1，其餘為 0 |
| `Long_Stay` | `Days_in_Shelter > 30` 記為 1，其餘為 0 |

## 5. 特徵與目標

Cell 11 建立的 `X` 包含：

- 類別特徵：`animal_type_intake`、`intake_type`、`intake_condition`、`sex_upon_intake`、`breed_intake`、`color_intake`
- 數值/時間特徵：`age_upon_intake`（此時仍是原始字串）、`intake_month`、`intake_weekday`
- 缺失值先以 `'Unknown'` 補齊

兩個目標：

- `y_adopted = df['Adopted']`
- `y_long_stay = df['Long_Stay']`

> 注意：此階段的 `age_upon_intake` 尚未轉成數值，真正建模時會在 `02_data_cleaning.ipynb` 轉成 `age_intake_years`，並使用清理後的類別欄位。

## 6. 輸出

Cell 12 將清理後的完整資料輸出：

```python
df.to_csv('Pet_Adoption_Merged.csv', index=False, encoding='utf-8-sig')
```

`02_data_cleaning.ipynb` 即讀取此檔（154,111 筆 × 40 欄）繼續分析。

## 7. 注意事項與限制

- `merge_asof` 會把離所結果配到「最近一次入所」，若同一隻動物有多次入所，較早的入所可能沒有被配到，這是此設計的取捨。
- 停留天數為浮點數（含小時換算），`Long_Stay` 以 30 天為門檻。
- 若 `Outcomes.csv` 的 `datetime` 格式混亂，`errors='coerce'` 會把無法解析的值變成 `NaT`，之後在 Cell 8 被刪除。
- 此 notebook 尚未處理類別稀有值、毛色順序、年齡字串轉數值，這些留到 `02_data_cleaning.ipynb`。
