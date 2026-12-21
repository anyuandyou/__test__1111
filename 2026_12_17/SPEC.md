# 規格書（SPEC.md）：模型參數（Model Parameters & Hyperparameters）講義與實作

## 1. 專案目標
建立一份關於機器學習「模型參數（Model Parameters & Hyperparameters）」的完整教學講義（Markdown）與對應的實作練習檔案（Jupyter Notebook `.ipynb`），協助學習者理解參數與超參數的差異、作用與調校方法。

## 2. 工作目錄與輸出檔案
- 工作目錄：`2026_12_17/`
- 講義檔案：`2026_12_17/chapters/model_parameters_and_hyperparameters.md`
- 實作檔案：`2026_12_17/chapters/model_parameters_and_hyperparameters.ipynb`

## 3. 講義規範（Markdown）
- 語言：一律使用繁體中文；專有名詞第一次出現時必須附上英文原文（例如：模型參數 Model Parameters、超參數 Hyperparameters、過擬合 Overfitting）。
- 格式規範：
  - 檔案開頭須包含「建立日期」與「重點摘要」區塊。
  - 必須包含「## 學習目標」小節。
- 內容結構：
  1. 學習目標
  2. 核心概念：模型參數（Model Parameters）vs. 超參數（Hyperparameters）的定義與比較表格
  3. 常見模型範例（如線性迴歸 Linear Regression 的權重/偏差 vs. 決策樹 Decision Tree 的最大深度 `max_depth`、KNN 的 `n_neighbors`）
  4. 超參數調校方法（網格搜尋 Grid Search、隨機搜尋 Random Search）與驗證集（Validation Set）的重要性
  5. 實作導覽與課後思考題

## 4. 實作規範（.ipynb）
- 語言與註解：繁體中文說明與註解，程式碼可正常執行。
- 使用套件：`scikit-learn`、`numpy`、`matplotlib`（或 `pandas`），確保環境可執行。
- 實作內容：
  1. 資料集準備與切分（訓練集 Training Set / 測試集 Test Set）。
  2. 觀察模型參數（以線性迴歸或邏輯斯迴歸為例，印出學到的權重 `coef_` 與截距 `intercept_`）。
  3. 觀察超參數對模型的影響（以決策樹 `max_depth` 或 KNN `n_neighbors` 為例，繪製訓練集與測試集準確率曲線，展示過擬合 Overfitting 與欠擬合 Underfitting）。
  4. 使用 `GridSearchCV` 進行超參數調校並輸出最佳超參數與分數。
