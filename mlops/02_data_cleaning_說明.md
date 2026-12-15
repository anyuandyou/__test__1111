## 建立日期

2026-12-15

## 重點摘要

- `02_data_cleaning.ipynb` 讀取 `Pet_Adoption_Merged.csv`，進行停留天數與年齡的 EDA（盒鬚圖、直方圖、Q-Q 圖、IQR 離群值、偏態與峰度）。
- 決定保留年齡的 IQR 離群值（約 20,077 筆、約 13%），因為多為合理的年長犬貓；停留天數也不直接刪除，而是用 `Long_Stay` 標籤與樹模型處理。
- 類別清理：缺失統一為 `Unknown`、雙色毛色依字母排序標準化、低頻類別合併（`intake_condition` < 20；`breed`/`color` 以 threshold = 100 併為 `Other`）。
- 以 One-Hot + 決策樹/隨機森林建立 `Adopted`、`Long_Stay` 雙模型，並以 `GroupShuffleSplit`、`GroupKFold` 依 `animal_id` 分組，避免同一動物跨訓練/測試集造成資料洩漏。
- 熱力圖（Pearson/Phi）只作關聯觀察；樹模型重要性顯示 `age_intake_years`、`sex_upon_intake_clean`、`intake_type_clean` 是主要訊號，`intake_weekday`、`intake_month`、`color_encoded` 影響很小。
- 結論：不需要因熱力圖刪特徵，樹狀模型可保留全部 9 個特徵；若要做特徵精簡，應以交叉驗證的前後比較為依據。

---

# 02_data_cleaning.ipynb 說明

## 1. 目的

此 notebook 承接 `01_data_cleaning.ipynb` 的合併結果，完成：

1. 數值特徵的 EDA 與離群值判斷。
2. 年齡字串轉數值（`age_intake_years`）。
3. 類別欄位的標準化與低頻類別合併。
4. 相關係數熱力圖與特徵關聯分析。
5. 決策樹、隨機森林建模、交叉驗證與門檻調整。

## 2. 執行流程

| Cell | 內容 |
|---|---|
| 0–3 | 掛載 Drive、匯入套件、設定繪圖風格 |
| 5–11 | `Days_in_Shelter` 的盒鬚圖、直方圖、Q-Q 圖、描述統計、IQR 離群值偵測 |
| 12–19 | 年齡轉數值 `age_intake_years`、年齡盒鬚圖與 IQR 離群值 |
| 20–25 | 欄位完整性、品種/毛色類別數、雙色毛色順序檢查 |
| 26–30 | 類別欄位清理與稀有類別合併 |
| 31–35 | 缺失值、年齡異常檢查、時間特徵萃取、模型特徵整理 |
| 36 | 以 `threshold=100` 產生 `breed_encoded`、`color_encoded`，並輸出 `Pet_Adoption_Cleaned.csv` |
| 37–49 | 決策樹前處理、初步訓練、特徵重要性 |
| 50–56 | 正式建模：分組切分、決策樹評估、ROC-AUC、GroupKFold 交叉驗證 |
| 57–59 | `Long_Stay` 分類門檻調整 |
| 60–63 | 隨機森林比較與最佳樹數量結論 |

## 3. 數值特徵 EDA 與離群值處理

### 3.1 停留天數 `Days_in_Shelter`

- 以盒鬚圖、0–365 天盒鬚圖、直方圖、Q-Q 圖觀察分佈。
- 計算偏態（skewness）與峰度（kurtosis），確認分佈明顯右偏、有長尾。
- 使用 IQR 規則偵測離群值：

```python
Q1 = data[column].quantile(0.25)
Q3 = data[column].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR
```

- 停留天數的極端值不直接刪除，而是保留並用 `Long_Stay`（> 30 天）作為模型目標，讓樹模型自行處理長尾。

### 3.2 年齡 `age_intake_years`

- 以 `age_to_years()` 將 `age_upon_intake` 字串（如 `2 years`、`3 months`、`4 weeks`、`10 days`）轉為以年為單位的數值。
- 使用嚴格正規表示式 `fullmatch`，只接受「數字 + 單位」格式，避免誤抓負數或混雜文字：

```python
r'(\d+)\s*(day|days|week|weeks|month|months|year|years)'
```

- 檢查無法轉換的年齡、年齡 > 20 歲的極端值、年齡 = 0 與負數。
- IQR 偵測到約 **20,077 筆**年齡離群值（約 **13%**）。最後**選擇保留**，因為這些多為年長但合理的犬貓，刪除會損失大量資料。

## 4. 類別欄位清理

### 4.1 基本清理（Cell 26）

建立 `*_clean` 欄位並去除空白，缺失統一補 `Unknown`：

- `animal_type_clean`
- `intake_type_clean`
- `sex_upon_intake_clean`
- `intake_condition_clean`

`intake_condition` 中出現次數 < 20 的類別合併為 `Rare_Condition`。

### 4.2 品種與毛色（Cell 27–30、36）

- 品種與毛色先去除多餘空白，缺失補 `Unknown`。
- 雙色毛色（含 `/`）依字母排序後重新組合，讓 `Brown/White` 與 `White/Brown` 視為同一類。
- 低頻類別合併：
  - 早期 Cell 27 以 `threshold=5` 合併為 `Other_Breed`。
  - 最終 Cell 36 重新以 `threshold=100` 建立 `breed_encoded`、`color_encoded`，未達門檻者併為 `Other`。

最終建模使用 `breed_encoded`、`color_encoded`（類別數大幅降低）。

### 4.3 最終資料集

- 資料量：**154,111 筆 × 40 欄**
- 模型特徵缺失值：**0**
- 輸出 `Pet_Adoption_Cleaned.csv` 供後續建模與部署使用。

## 5. 相關性熱力圖

Cell 39–41 的熱力圖作法：

1. 對類別特徵做 `pd.get_dummies`（One-Hot）。
2. 計算 `corr_matrix = corr_data.corr(numeric_only=True)`。
3. 取與 `Adopted`、`Long_Stay` 絕對相關最高的前 10 個 one-hot 欄位。
4. 合併兩個目標後繪製子矩陣熱力圖。

與 `Adopted` 相關較高的欄位（絕對值）：

| 欄位 | 相關係數 |
|---|---|
| `sex_upon_intake_Unknown` | 0.228 |
| `intake_type_Public Assist` | 0.184 |
| `age_intake_years` | 0.180 |
| `intake_type_Wildlife` | 0.165 |
| `intake_type_Owner Surrender` | 0.153 |

與 `Long_Stay` 相關較高的欄位：

| 欄位 | 相關係數 |
|---|---|
| `animal_type_intake_Cat` | 0.148 |
| `animal_type_intake_Dog` | 0.116 |
| `sex_upon_intake_Unknown` | 0.109 |
| `breed_encoded_Domestic Shorthair` | 0.100 |
| `breed_encoded_Domestic Shorthair Mix` | 0.077 |

觀察：

- 所有相關係數都偏低（最高約 0.23），代表沒有單一特徵能主導結果。
- 熱力圖中的 one-hot 欄位本質上是二分變數，Pearson 相關係數等同 Phi 係數，只能反映線性/單調關聯。
- 熱力圖只挑選前 10 名特徵，並非全部特徵；且未呈現非線性與特徵交互作用。

## 6. 模型建置

### 6.1 前處理

```python
ColumnTransformer([
    ('cat', Pipeline([
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore'))
    ]), categorical_features),
    ('num', Pipeline([
        ('imputer', SimpleImputer(strategy='median'))
    ]), numerical_features)
])
```

- 類別特徵：`animal_type_clean`、`intake_type_clean`、`intake_condition_clean`、`sex_upon_intake_clean`、`breed_encoded`、`color_encoded`
- 數值特徵：`age_intake_years`、`intake_month`、`intake_weekday`
- 編碼後維度：**263 維**

### 6.2 切分方式

- 初版 Cell 43–49 使用一般 `train_test_split`。
- 正式版 Cell 50–56 改用 `GroupShuffleSplit` 與 `GroupKFold`，以 `animal_id` 分組：
  - 訓練：123,349 筆
  - 測試：30,762 筆

### 6.3 決策樹結果（Test）

| 目標 | Accuracy | Precision | Recall | F1-score |
|---|---|---|---|---|
| `Adopted` | 0.6670 | 0.6956 | 0.6876 | 0.6916 |
| `Long_Stay` | 0.8054 | 0.6223 | 0.2194 | 0.3244 |

`Long_Stay` 的 Recall 明顯偏低，代表多數長期滯留動物沒有被抓出來。

### 6.4 ROC-AUC

| 目標 | ROC-AUC |
|---|---|
| `Adopted` | 0.7414 |
| `Long_Stay` | 0.7556 |

### 6.5 GroupKFold 五折交叉驗證

| 指標 | `Adopted` | `Long_Stay` |
|---|---|---|
| Accuracy | 0.6853 | 0.8060 |
| Precision | 0.6703 | 0.6261 |
| Recall | 0.8266 | 0.2412 |
| F1 | 0.7398 | 0.3481 |
| ROC-AUC | 0.7411 | 0.7561 |

### 6.6 門檻調整（`Long_Stay`）

| 門檻 | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| 0.5 | 0.8062 | 0.6116 | 0.2464 | 0.3513 |
| 0.4 | 0.7958 | 0.5287 | 0.3788 | 0.4413 |
| 0.3 | 0.7751 | 0.4733 | 0.4989 | 0.4858 |
| 0.2 | 0.6853 | 0.3728 | 0.7003 | 0.4866 |
| 0.1 | 0.4504 | 0.2691 | 0.9217 | 0.4166 |

若業務目標是「寧可多關懷、不要漏接」，0.2 左右的門檻能在 Recall 與 F1 間取得較好的平衡。

### 6.7 隨機森林比較（Cell 61）

| 目標 | Accuracy | Precision | Recall | F1-score |
|---|---|---|---|---|
| `Adopted` | 0.6900 | 0.6853 | 0.7933 | 0.7354 |
| `Long_Stay` | 0.7170 | 0.3967 | 0.6324 | 0.4876 |

隨機森林在 `Long_Stay` 的 Recall 與 F1 明顯優於單棵決策樹，但也付出 Precision 下降的代價。notebook 結論認為 `n_estimators=80` 已能接近 150/200 棵樹的表現，可節省運算時間。

## 7. 特徵重要性

### 7.1 決策樹（Cell 50，百分比）

| 特徵 | `Adopted` | `Long_Stay` |
|---|---|---|
| `age_intake_years` | 35.03 | 60.09 |
| `sex_upon_intake_clean` | 31.38 | 11.78 |
| `intake_type_clean` | 25.43 | 4.99 |
| `intake_condition_clean` | 5.82 | 1.39 |
| `animal_type_clean` | 1.74 | 9.87 |
| `breed_encoded` | 0.45 | 11.12 |
| `intake_month` | 0.11 | 0.36 |
| `color_encoded` | 0.04 | 0.08 |
| `intake_weekday` | 0.00 | 0.33 |

### 7.2 隨機森林（Cell 61，百分比）

| 特徵 | `Adopted` | `Long_Stay` |
|---|---|---|
| `intake_type_clean` | 31.45 | 7.25 |
| `sex_upon_intake_clean` | 24.79 | 13.46 |
| `age_intake_years` | 17.58 | 33.14 |
| `breed_encoded` | 9.47 | 18.64 |
| `intake_condition_clean` | 8.35 | 5.85 |
| `animal_type_clean` | 4.96 | 13.60 |
| `color_encoded` | 2.48 | 5.05 |
| `intake_weekday` | 0.51 | 0.53 |
| `intake_month` | 0.42 | 2.49 |

## 8. 根據熱力圖，需要刪除特徵嗎？

**結論：不需要因為熱力圖而刪特徵，建議保留全部 9 個特徵。** 理由如下：

1. **熱力圖只看得到線性關聯**：One-Hot 後的欄位是二分變數，Pearson 相關係數等同 Phi 係數，只能反映線性/單調關係；樹模型的分裂是非線性、且會自動處理特徵交互作用，低相關不代表沒有用。
2. **熱力圖不是全部特徵**：圖中只顯示各目標相關最高的前 10 名 one-hot 欄位，並非完整特徵集合，不能據此推論某特徵應被刪除。
3. **樹狀模型對無關特徵具容忍度**：決策樹與隨機森林在每次分裂時會挑選當下最有資訊量的特徵，無用特徵頂多少被選到，不會像線性模型那樣嚴重扭曲權重。隨機森林更能稀釋雜訊特徵。
4. **高相關的 one-hot 欄位是訊號，不是冗餘**：例如 `sex_upon_intake_Unknown`、`intake_type_Wildlife`、`animal_type_intake_Other` 與 `Adopted` 的相關，反映的是「野生動物或性別未判定者較不易被領養」這類真實情況，不應刪除。

若仍希望精簡模型，可考慮以下「有條件的刪除」，但務必用交叉驗證比較：

- 候選移除：`intake_weekday`（重要性 0.00–0.53%）、`intake_month`（0.11–2.49%）、`color_encoded`（0.04–5.05%）。
- 不建議移除：`breed_encoded` 對 `Long_Stay` 的重要性達 11–19%，`animal_type_clean` 對 `Long_Stay` 也有約 10–14%。
- 建議做法：固定 `GroupKFold` 與相同模型參數，跑「全特徵 vs 移除候選特徵」的 ablation，若 ROC-AUC/F1 沒有明顯下降，再考慮移除。以目前重要性來看，移除上述三者的效益有限。

比起刪特徵，更值得優先處理的是：

1. `Long_Stay` 類別不平衡造成 Recall 偏低，應用門檻調整或代價敏感學習改善。
2. 高基數的 `breed`/`color` 造成 263 維稀疏 One-Hot，可評估 target encoding、降低類別數或特徵雜湊。
3. 確保不使用 `Days_in_Shelter`、`Adopted` 等事後或目標衍生欄位作為特徵，避免資料洩漏。

## 9. 注意事項

- 熱力圖使用原始類別欄位（`animal_type_intake` 等）做 One-Hot；最終模型使用清理後欄位（`animal_type_clean` 等），兩者欄位名稱不同但語意相近。
- `02_data_cleaning.ipynb` 前段有多次重複清理（Cell 26–28 與 Cell 36），最終以 Cell 36 的 `breed_encoded`、`color_encoded` 為準。
- Cell 43–49 是初步、未分組的模型測試；正式評估請以 Cell 50 之後的 `GroupShuffleSplit`/`GroupKFold` 結果為準。
