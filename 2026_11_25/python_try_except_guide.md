## 建立日期

2026-11-25

## 重點摘要

- 區分語法錯誤（SyntaxError）與執行時期例外（Exception），並精準捕捉特定例外而非裸寫 `except:`。
- 掌握 `try...except...else...finally` 四段式流程控制，善用 `raise`、自訂例外類別與例外鏈設計清晰的錯誤處理。
- 遵循 Pythonic 的 EAFP 設計哲學，並結合 `unittest` 驗證例外行為以確保程式品質。

---

# Python `try...except` 例外處理課程講義：由淺至深完全攻略

> 本講義為 `2026_11_25` 課堂教材，帶你從最基礎的錯誤觀念出發，循序漸進掌握 `try...except...else...finally`、`raise` 主動拋錯、自訂例外類別、Pythonic 設計哲學，以及如何用 `unittest` 驗證例外行為。

---

## 目錄
1. [階段一：認識錯誤與例外（觀念入門）](#階段一認識錯誤與例外觀念入門)
   - [1.1 語法錯誤 (SyntaxError) vs 執行時期例外 (Exception)](#11-語法錯誤-syntaxerror-vs-執行時期例外-exception)
   - [1.2 為什麼需要例外處理？](#12-為什麼需要例外處理)
   - [1.3 常見內建例外速查表](#13-常見內建例外速查表)
2. [階段二：基礎防護罩 `try...except`（核心語法）](#階段二基礎防護罩-tryexcept核心語法)
   - [2.1 基本語法與運作流程](#21-基本語法與運作流程)
   - [2.2 精準捕捉特定例外與 `as e`](#22-精準捕捉特定例外與-as-e)
   - [2.3 常見地雷：為什麼不要裸寫 `except:`？](#23-常見地雷為什麼不要裸寫-except)
3. [階段三：完整流程控制 `try - except - else - finally`（進階語法）](#階段三完整流程控制-try---except---else---finally進階語法)
   - [3.1 多個 `except` 分流與繼承順序](#31-多個-except-分流與繼承順序)
   - [3.2 合併捕捉多個例外](#32-合併捕捉多個例外)
   - [3.3 `else` 與 `finally` 的職責分工](#33-else-與-finally-的職責分工)
   - [3.4 四段式執行流程圖](#34-四段式執行流程圖)
4. [階段四：主動出擊 `raise` 與自訂例外（實務設計）](#階段四主動出擊-raise-與自訂例外實務設計)
   - [4.1 使用 `raise` 主動拋出例外（結合 `calc.py` 實例）](#41-使用-raise-主動拋出例外結合-calcpy-實例)
   - [4.2 捕捉後記錄並重新拋出（Re-raise）](#42-捕捉後記錄並重新拋出re-raise)
   - [4.3 自訂例外類別（Custom Exceptions）](#43-自訂例外類別custom-exceptions)
   - [4.4 例外鏈（`raise ... from ...`）](#44-例外鏈raise--from-)
5. [階段五：Pythonic 哲學與單元測試驗證（大師進階）](#階段五pythonic-哲學與單元測試驗證大師進階)
   - [5.1 EAFP vs LBYL 設計哲學](#51-eafp-vs-lbyl-設計哲學)
   - [5.2 實務常見反模式（Anti-patterns）](#52-實務常見反模式anti-patterns)
   - [5.3 使用 `unittest` 驗證例外（結合 `tests/test_calc.py`）](#53-使用-unittest-驗證例外結合-teststest_calcpy)
6. [階段六：隨堂練習與參考解答](#階段六隨堂練習與參考解答)
   - [練習 1（基礎）：安全整數轉換與防呆](#練習-1基礎安全整數轉換與防呆)
   - [練習 2（進階）：結合 `calc.divide` 的互動式安全計算機](#練習-2進階結合-calcdivide-的互動式安全計算機)
   - [練習 3（挑戰）：自訂例外類別與驗證](#練習-3挑戰自訂例外類別與驗證)

---

## 階段一：認識錯誤與例外（觀念入門）

### 1.1 語法錯誤 (SyntaxError) vs 執行時期例外 (Exception)

在 Python 中，「程式出錯」大致可分為兩大類：

| 類型 | 發生時機 | 常見原因 | 能否用 `try...except` 攔截？ | 範例 |
| :--- | :--- | :--- | :--- | :--- |
| **語法錯誤 (`SyntaxError`)** | 程式執行**前**（編譯/解析階段） | 漏括號、冒號、縮排錯誤、拼錯關鍵字 | ❌ **不能**（直譯器根本無法開始執行） | `if x > 0`（漏冒號 `:`） |
| **執行時期例外 (`Exception`)** | 程式執行**中**（Runtime） | 語法正確，但資料或環境超出預期 | ✅ **可以**（可用 `try...except` 妥善處理） | `10 / 0`、`int("abc")` |

```python
# SyntaxError：還沒執行就會直接報錯，try...except 救不了
# print("Hello"

# Exception：語法完全合法，執行到該行時才會拋出 ZeroDivisionError
print(10 / 0)
```

### 1.2 為什麼需要例外處理？

沒有例外處理時，只要遇到一個預期外的輸入（例如使用者輸入文字而非數字、除數為 `0`、檔案不存在），整個程式就會**直接崩潰終止**。

加上適當的例外處理後，程式可以：
1. **優雅降級（Graceful Degradation）**：給予使用者清楚的提示，而不是印出整頁紅色 Traceback。
2. **維持服務運作**：在迴圈或批次處理中跳過異常資料，讓其他正常任務繼續完成。
3. **保護資源**：確保檔案、資料庫連線等資源在出錯時仍能正確關閉。

### 1.3 常見內建例外速查表

| 例外類別 | 觸發原因 | 常見範例 |
| :--- | :--- | :--- |
| `ZeroDivisionError` | 除以零或對零取餘數 | `10 / 0`、`10 % 0` |
| `ValueError` | 型別正確但**值**不合理 | `int("abc")`、`divide(10, 0)`（自訂檢查） |
| `TypeError` | 運算或函式套用到錯誤的**型別** | `"10" + 5`、`len(123)` |
| `KeyError` | 字典查詢不到指定的鍵 | `{"a": 1}["b"]` |
| `IndexError` | 序列索引超出範圍 | `[1, 2, 3][5]` |
| `FileNotFoundError` | 嘗試開啟不存在的檔案 | `open("not_exist.txt")` |

---

## 階段二：基礎防護罩 `try...except`（核心語法）

### 2.1 基本語法與運作流程

```python
try:
    # 可能會發生例外的程式碼
    result = 10 / 0
except ZeroDivisionError:
    # 當發生 ZeroDivisionError 時的補救措施
    print("錯誤：除數不能為零！")
```

運作原則：
- 若 `try` 區塊**沒有出錯**：跳過 `except` 區塊，繼續往下執行。
- 若 `try` 區塊**發生例外**：立即中斷 `try` 內後續程式碼，跳進對應的 `except` 區塊處理。

### 2.2 精準捕捉特定例外與 `as e`

使用 `as e` 可以將例外物件綁定到變數 `e`，藉此取得錯誤訊息或記錄 Log：

```python
text = "abc"
try:
    number = int(text)
    print(f"轉換成功：{number}")
except ValueError as e:
    print(f"輸入格式錯誤，無法轉為整數（詳細原因：{e}）")
```

### 2.3 常見地雷：為什麼不要裸寫 `except:`？

初學者常寫出以下程式碼，這在實務上是**高風險寫法**：

```python
# ❌ 不建議：裸寫 except: 會連 Ctrl+C (KeyboardInterrupt) 與 SystemExit 都攔截
try:
    user_input = input("請輸入數字：")
    num = int(user_input)
except:
    print("發生錯誤")
```

**原因：**
1. 裸寫 `except:` 會攔截 `BaseException` 底下的所有系統級訊號（例如使用者按 `Ctrl+C` 想強制中斷程式的 `KeyboardInterrupt`）。
2. 會掩蓋真正的程式 Bug（例如變數名稱打錯的 `NameError`），讓你誤以為只是輸入錯誤。

> **最佳實踐**：永遠明確指定要捕捉的例外類型（例如 `except ValueError:`），最多在最外層框架才使用 `except Exception as e:` 記錄未預期錯誤。

---

## 階段三：完整流程控制 `try - except - else - finally`（進階語法）

### 3.1 多個 `except` 分流與繼承順序

當一段程式可能出現多種不同錯誤時，可以用多個 `except` 分別處理：

```python
try:
    raw = input("請輸入除數：")
    divisor = int(raw)
    result = 100 / divisor
except ValueError:
    print("請輸入有效的整數！")
except ZeroDivisionError:
    print("除數不可為 0！")
```

> [!WARNING]
> **繼承順序規則**：Python 的例外有繼承階層（例如 `FileNotFoundError` 是 `OSError` 的子類別，所有常見例外都是 `Exception` 的子類別）。撰寫多個 `except` 時，**子類別必須放在父類別前面**，否則父類別會先攔截，導致後面的子類別永遠執行不到。

### 3.2 合併捕捉多個例外

若多種例外需要採取**相同**的處理邏輯，可用 Tuple 合併：

```python
try:
    raw = input("請輸入非零整數：")
    result = 100 / int(raw)
except (ValueError, ZeroDivisionError) as e:
    print(f"計算失敗，請確認輸入為非零整數（{e}）")
```

### 3.3 `else` 與 `finally` 的職責分工

| 區塊 | 執行時機 | 典型用途 |
| :--- | :--- | :--- |
| `try` | 一定進入 | 放置**最小範圍**可能拋出例外的程式碼 |
| `except` | `try` 發生對應例外時 | 錯誤處理、回傳預設值、記錄 Log |
| `else` | `try` **完全沒有**發生例外時 | 放置「確認成功後才要做的事」，避免意外攔截到後續程式碼的例外 |
| `finally` | **無論是否發生例外**（甚至有 `return`）都會執行 | 關閉檔案、釋放連線、清理暫存資源 |

```python
def read_number_from_file(path):
    f = None
    try:
        f = open(path, "r", encoding="utf-8")
        content = f.read().strip()
        value = int(content)
    except FileNotFoundError:
        print(f"找不到檔案：{path}")
        return None
    except ValueError:
        print("檔案內容不是有效的整數")
        return None
    else:
        print("讀取與轉型皆成功！")
        return value
    finally:
        if f is not None:
            f.close()
            print("檔案已安全關閉")
```

### 3.4 四段式執行流程圖

```mermaid
flowchart TD
    A["進入 try 區塊"] --> B{"是否發生例外?"}
    B -- "是" --> C{"是否有匹配的 except?"}
    C -- "是" --> D["執行對應 except 區塊"]
    C -- "否" --> E["執行 finally 區塊後向上層拋出例外"]
    B -- "否" --> F["執行 else 區塊"]
    D --> G["執行 finally 區塊"]
    F --> G
    G --> H["結束 try 結構，繼續後續程式"]
```

---

## 階段四：主動出擊 `raise` 與自訂例外（實務設計）

### 4.1 使用 `raise` 主動拋出例外（結合 `calc.py` 實例）

有時候程式不會自己報錯，但**違反了業務邏輯或函式契約**。這時我們應該主動使用 `raise` 提早失敗（Fail-Fast），而不是回傳模糊的 `None` 或 `-1`。

以本課堂目錄的 `calc.py` 為例：

```python
def divide(a, b):
    """回傳 a 除以 b 的結果；當 b 為 0 時拋出 ValueError。"""
    if b == 0:
        raise ValueError("除數不可為零")
    return a / b
```

這裡我們把原本會觸發系統 `ZeroDivisionError` 的情況，轉為語意明確的 `ValueError("除數不可為零")`，讓呼叫端（Caller）能清楚知道錯誤原因並統一處理。

### 4.2 捕捉後記錄並重新拋出（Re-raise）

若你需要在函式內部先記錄錯誤訊息，但仍希望交由外層決定如何處理，可以在 `except` 區塊中單獨寫 `raise`：

```python
def safe_calculate(a, b):
    try:
        return divide(a, b)
    except ValueError as e:
        print(f"[LOG] 計算發生異常：{e}")
        raise  # 原封不動將原本的例外與 Traceback 繼續往上拋
```

### 4.3 自訂例外類別（Custom Exceptions）

在大型專案中，繼承 `Exception` 建立專屬例外類別，能讓錯誤分類更清晰：

```python
class InsufficientBalanceError(Exception):
    """餘額不足時拋出的自訂例外。"""
    def __init__(self, balance, amount):
        self.balance = balance
        self.amount = amount
        super().__init__(f"餘額不足：目前餘額 {balance}，欲提領 {amount}")


def withdraw(balance, amount):
    if amount > balance:
        raise InsufficientBalanceError(balance, amount)
    return balance - amount


try:
    withdraw(500, 1000)
except InsufficientBalanceError as e:
    print(e)
```

### 4.4 例外鏈（`raise ... from ...`）

當你在捕捉底層例外後想包裝成更高階的業務例外時，使用 `from` 可以保留原始例外原因（`__cause__`），方便日後除錯：

```python
class ConfigLoadError(Exception):
    pass


def load_port(raw_port):
    try:
        return int(raw_port)
    except ValueError as err:
        raise ConfigLoadError(f"設定檔 port 格式無效：{raw_port}") from err
```

---

## 階段五：Pythonic 哲學與單元測試驗證（大師進階）

### 5.1 EAFP vs LBYL 設計哲學

Python 社群非常推崇 **EAFP** 風格：

- **LBYL（Look Before You Leap，三思而後行）**：執行前先用 `if` 檢查所有條件。
- **EAFP（Easier to Ask for Forgiveness than Permission，先嘗試，出錯再補救）**：直接執行，用 `try...except` 處理例外。

```python
user = {"name": "Alice"}

# LBYL 寫法（先檢查）
if "age" in user:
    age = user["age"]
else:
    age = 0

# EAFP 寫法（Pythonic：直接嘗試，出錯再補救）
try:
    age = user["age"]
except KeyError:
    age = 0
```

> **為什麼 Python 偏好 EAFP？**
> 1. 正常路徑沒有多餘的條件檢查，執行效率佳且可讀性高。
> 2. 避免「檢查完到實際使用之間狀態改變」的競爭條件（Race Condition，例如檢查檔案存在後下一毫秒檔案就被刪除了）。

### 5.2 實務常見反模式（Anti-patterns）

1. **靜默吞錯（Swallowing Exceptions）**：
   ```python
   # ❌ 發生任何錯誤都完全沒紀錄，Debug 地獄
   try:
       do_something()
   except Exception:
       pass
   ```
2. **`try` 區塊包得太大**：
   把幾十行無關的程式碼全部塞進同一個 `try`，會讓人無法判斷究竟是哪一行出錯。請只包住真正可能拋出預期例外的那 1~3 行。

### 5.3 使用 `unittest` 驗證例外（結合 `tests/test_calc.py`）

寫好會 `raise` 例外的函式後，測試時不能只測正常情況，還要驗證「該報錯的時候是否真的有報錯」。

以本堂課的 `tests/test_calc.py` 為例，我們使用 `self.assertRaises(...)` 搭配 `with` 語法：

```python
import unittest
from calc import divide


class TestCalc(unittest.TestCase):
    def test_divide_normal(self):
        self.assertEqual(divide(10, 2), 5)

    def test_divide_by_zero(self):
        with self.assertRaises(ValueError) as ctx:
            divide(10, 0)
        self.assertEqual(str(ctx.exception), "除數不可為零")
```

這能確保：
1. `divide(10, 0)` 確實拋出 `ValueError`。
2. 錯誤訊息完全符合 `"除數不可為零"` 的規格要求。

---

## 階段六：隨堂練習與參考解答

### 練習 1（基礎）：安全整數轉換與防呆
請寫一個函式 `ask_int(prompt)`，重複要求使用者輸入，直到輸入合法整數才回傳該整數；若輸入非整數，印出提示並繼續詢問。

<details>
<summary>點擊查看參考解答</summary>

```python
def ask_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("輸入無效，請輸入一個整數！")
```

</details>

---

### 練習 2（進階）：結合 `calc.divide` 的互動式安全計算機
請撰寫一段程式，讀取兩個數字 `a`、`b`，呼叫 `calc.divide(a, b)` 並印出結果。需分別處理「輸入無法轉為浮點數」與「除數為零」兩種錯誤，並在最後印出 `"本次計算結束"`。

<details>
<summary>點擊查看參考解答</summary>

```python
from calc import divide

try:
    a = float(input("請輸入被除數："))
    b = float(input("請輸入除數："))
    ans = divide(a, b)
except ValueError as e:
    print(f"輸入或數值錯誤：{e}")
else:
    print(f"計算結果：{ans}")
finally:
    print("本次計算結束")
```

</details>

---

### 練習 3（挑戰）：自訂例外類別與驗證
請定義一個自訂例外 `NegativeScoreError(Exception)`，並實作函式 `register_score(score)`：若分數小於 `0` 或大於 `100` 時拋出對應錯誤（負數拋出 `NegativeScoreError`，超過 `100` 拋出 `ValueError`），合法則回傳 `score`。

<details>
<summary>點擊查看參考解答</summary>

```python
class NegativeScoreError(Exception):
    """分數小於 0 時拋出。"""


def register_score(score):
    if score < 0:
        raise NegativeScoreError(f"分數不可為負數：{score}")
    if score > 100:
        raise ValueError(f"分數不可超過 100：{score}")
    return score
```

</details>
