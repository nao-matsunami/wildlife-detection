---
title: 獣害検出AI デモ
emoji: 🦌
colorFrom: green
colorTo: blue
sdk: streamlit
sdk_version: "1.28.0"
app_file: app.py
pinned: false
license: mit
---

# 獣害検出AI デモ

トレイルカメラ映像から野生動物（イノシシ・シカ・クマ等）を自動検出するAIデモアプリケーション。

## 概要

中山間地域で深刻化する獣害問題に対応するため、AIを活用した自動検出システムのプロトタイプです。

### 特徴

- 🎯 **リアルタイム検出**: YOLOv8による高速な物体検出
- 📊 **危険度判定**: 検出した動物の危険度を自動分類
- 🖼️ **簡単操作**: 画像をアップロードするだけで検出
- 📱 **レスポンシブ**: PC・スマートフォン対応

## 検出可能な動物

| 動物 | 危険度 | 備考 |
|------|--------|------|
| クマ | 🔴 高 | 人身被害リスク |
| イノシシ | 🟡 中 | 農作物被害 |
| シカ | 🟡 中 | 農作物・森林被害 |
| タヌキ等 | 🟢 低 | 軽微な被害 |

## セットアップ

```bash
# リポジトリをクローン
git clone https://github.com/your-repo/himi-wildlife-detection.git
cd himi-wildlife-detection

# 仮想環境を作成
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係をインストール
pip install -r requirements.txt

# アプリを起動
streamlit run app.py
```

## デプロイ

### Streamlit Cloud

1. GitHubにリポジトリをプッシュ
2. [share.streamlit.io](https://share.streamlit.io) でデプロイ
3. `app.py` をメインファイルに指定

### Render.com

1. Web Serviceを作成
2. Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## 技術スタック

- **フロントエンド**: Streamlit
- **物体検出**: YOLOv8 (Ultralytics)
- **画像処理**: OpenCV, Pillow
- **深層学習**: PyTorch

## 今後の拡張予定

- [ ] 日本の野生動物に特化したカスタムモデル
- [ ] 動画からのリアルタイム検出
- [ ] LINE/Slack通知連携
- [ ] 検出ログのダッシュボード
- [ ] エッジデバイス（Raspberry Pi等）対応

## 活用シーン

1. **農地監視**: トレイルカメラと連携し、侵入を自動検知
2. **効果測定**: 獣害対策（電気柵等）の効果を定量評価
3. **生態調査**: 野生動物の出現頻度・時間帯を分析
4. **早期警戒**: 危険な動物（クマ等）の接近を通知

## ライセンス

MIT License

## 開発

氷見AI実装ラボ / Himi AI Implementation Lab
https://himi-ai-lab.jp

---

**お問い合わせ**: info@himi-ai-lab.jp
