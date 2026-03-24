# DocSimCLI


DocSimCLI 是一個輕量級的工具，專門用於分析 10-K 文件的文本相似度。

此工具提供一個簡單且可重現的處理流程，用來：

將原始文本轉換為向量表示（基於 TF）
使用 cosine 與 Jaccard 指標計算文件相似度
快速比較不同財報文件之間的揭露內容差異

目前本專案處於可行性驗證階段，重點放在核心功能與基本可用性。

本工具預期作為財報文本分析流程中的基礎工具，用於計算文件相似度。

------------------------------------------------------------------------

## Core Features

-   Text → Vector（TF-based）\
-   Similarity computation:
    -   Cosine similarity（向量角度）
    -   Jaccard similarity（集合重疊）\
-   支援：
    -   原始文件比較
    -   向量檔比較

------------------------------------------------------------------------

## Usage

### 1. Vectorize text

``` bash
python main.py vectorize input.txt --output output.vec
```

將文本轉為 TF 向量並存成 `.vec`

------------------------------------------------------------------------

### 2. Compare raw documents

``` bash
python main.py compare a.txt b.txt --metric cosine
python main.py compare a.txt b.txt --metric jaccard
```

直接比較兩份文件

------------------------------------------------------------------------

### 3. Compare vectors

``` bash
python main.py sim a.vec b.vec --metric cosine
python main.py sim a.vec b.vec --metric jaccard
```

比較已向量化結果

------------------------------------------------------------------------

## How It Works

Text → Tokenize → TF Vector → Similarity

-   Tokenization：lowercase + whitespace split\
-   Vector：Term Frequency（非 TF-IDF）\
-   Cosine：考慮詞頻權重\
-   Jaccard：
    -   文件：token set
    -   向量：non-zero index set

------------------------------------------------------------------------

## Constraints

-   `--metric ∈ {cosine, jaccard}`
-   僅支援簡單 tokenization（無 stopwords / stemming）
-   向量比較前會自動對齊 vocabulary

------------------------------------------------------------------------

## Error Handling

  Case                 Behavior
  -------------------- -------------
  File not found       exit code 1
  Invalid metric       exit code 2
  Dimension mismatch   exit code 3

------------------------------------------------------------------------
# Future Work（未來發展）

為了提升在真實 10-K 資料上的穩定性與可擴展性，未來將進行以下優化：

1. 文本前處理流程
使用 BeautifulSoup 解析 HTML 文件
移除表格、script、style 與 URL
進行文本正規化（空白、編碼、標點符號）
2. 模組化架構
重構為多模組設計（preprocess、vectorize、similarity）
提升可維護性與擴展性
------------------------------------------------------------------------
