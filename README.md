# My Portfolio Dashboard

Streamlit で作る株式ポートフォリオ管理ダッシュボード。

保有銘柄を登録すると、Yahoo Finance から現在の株価を自動取得し、評価額・損益率をリアルタイムで表示します。

## 機能

- 保有銘柄の登録・編集・削除
- Yahoo Finance から現在株価を自動取得
- 総投資額・評価額・トータルリターンの表示
- ポートフォリオ構成比の円グラフ
- 並び替え（損益率、評価額など）

## セットアップ

### 必要なもの

- Python 3.13 以上
- [uv](https://docs.astral.sh/uv/)（Python パッケージマネージャ）

### インストール

```bash
git clone https://github.com/tradetechsys-code/my-portfolio-dashboard.git
cd my-portfolio-dashboard
uv sync
```

### 起動

```bash
uv run streamlit run main.py
```

Windows の場合は `Myポートフォリオ管理ツール.bat` をダブルクリックでも起動できます。

## 使い方

1. ブラウザが自動で開きます（`http://localhost:8501`）
2. 画面下部の「新規銘柄登録」から銘柄を追加
3. 銘柄コード（例: `7203`）、銘柄名、取得日、取得単価、株数を入力
4. 登録すると自動で現在株価を取得し、損益を計算します

## データ

保有銘柄データは `data.json` に保存されます。サンプルデータが含まれているので、そのまま起動して動作確認できます。
