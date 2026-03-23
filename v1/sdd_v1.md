# SDD v1.0 — DocSimCLI (Revised with Jaccard Integration)

## 1. 專案概覽（Project Overview）

- 程式名稱：DocSimCLI
- 版本：v1.0
- 一句話描述：A CLI tool for vectorizing text documents and computing similarity scores.
- 目標使用者：需要進行文件相似度分析的研究者與資料科學家
- 核心價值：
  - 將非結構化文本轉為可比較的向量
  - 提供統一 CLI pipeline（vectorize → similarity）
  - 支援多種相似度計算方法（cosine, jaccard）

---

## 2. CLI 介面規格（Interface Specification）

### 指令規格

| 指令 | 參數 | 說明 | 範例 |
|---|---|---|---|
| vectorize | `<file>` `--output FILE` `--method tfidf` | 將文本轉為向量 | program vectorize a.txt --output a.vec |
| compare | `<file1> <file2> --metric TEXT` | 直接比較兩文件 | program compare a.txt b.txt --metric cosine |
| sim | `<vec1> <vec2> --metric TEXT` | 比較向量 | program sim a.vec b.vec --metric jaccard |

### 參數限制

- `--metric ∈ {cosine, jaccard}`
- `--method ∈ {tfidf}`

### 輸出規格

| 指令 | stdout |
|---|---|
| vectorize | Vector saved to <output> |
| compare | Similarity (<metric>): <score> |
| sim | Similarity (<metric>): <score> |

---

## 3. 資料模型（Data Model）

### Document
| 欄位 | 型別 | 說明 | 必填 |
|---|---|---|---|
| file_path | str | 文件路徑 | ✅ |
| content | str | 文件內容 | ✅ |

---

### TokenizedDocument
| 欄位 | 型別 | 說明 | 必填 |
|---|---|---|---|
| tokens | list[str] | 分詞後詞彙（lowercase, remove stopwords） | ✅ |

---

### Vector
| 欄位 | 型別 | 說明 | 必填 |
|---|---|---|---|
| values | list[float] | TF-IDF 向量 | ✅ |
| dimension | int | 向量維度 | ✅ |
| vocabulary | dict[str, int] | 詞彙索引 | ✅ |
| method | str | 向量化方法 | ✅ |

---

### SimilarityResult
| 欄位 | 型別 | 說明 | 必填 |
|---|---|---|---|
| input1 | str | 文件或向量路徑 | ✅ |
| input2 | str | 文件或向量路徑 | ✅ |
| metric | str | 相似度方法 | ✅ |
| score | float | 相似度分數 | ✅ |

---

### Similarity Methods

#### Cosine Similarity
- Input: Vector
- Based on angle between vectors

#### Jaccard Similarity
- Input:
  - Token set（用於 compare 指令）
  - Non-zero index set of vector（用於 sim 指令）
- 定義：
  J(A, B) = |A ∩ B| / |A ∪ B|
- 特性：
  - 僅考慮詞是否出現（binary）
  - 不使用 TF-IDF 權重

---

### 資料轉換流程

Document → TokenizedDocument → Vector → SimilarityResult

---

## 4. 模組架構（Module Design）

```mermaid
graph TD
    A[main.py CLI] --> B[parser.py]
    A --> C[vectorizer.py]
    A --> D[similarity.py]

    B --> E[tokenizer.py]
    C --> F[tfidf]

    D --> G[cosine vector-based]
    D --> H[jaccard]

    H --> I[token-set from raw text]
    H --> J[index-set from vector]
```

---

## 5. 錯誤處理規格（Error Handling）

| 情境 | 預期行為 | 退出碼 |
|---|---|---|
| 檔案不存在 | Error: file not found | 1 |
| metric 無效 | Error: invalid metric | 2 |
| 向量維度不同 | Error: dimension mismatch | 3 |
| 缺少參數 | 顯示 usage | 4 |
| union = 0 (Jaccard) | return 0 | 0 |

---

## 6. 測試案例（Test Cases）

| # | 輸入指令 | 預期輸出 | 通過條件 |
|---|---|---|---|
| 1 | program vectorize a.txt --output a.vec | Vector saved | exit code 0 |
| 2 | program compare a.txt b.txt --metric cosine | Similarity (cosine): X | stdout 含 cosine |
| 3 | program sim a.vec b.vec --metric cosine | Similarity | exit code 0 |
| 4 | program compare a.txt b.txt --metric invalid | Error | exit code !=0 |
| 5 | program vectorize missing.txt | Error | exit code !=0 |
| 6 | program compare a.txt b.txt --metric jaccard | Similarity (jaccard): X | stdout 含 jaccard |
| 7 | program sim a.vec b.vec --metric jaccard | Similarity | exit code 0 |
